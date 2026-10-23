
from datetime import datetime, timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.utils import timezone

from smartparking.booking.models import Booking
from .models import ParkingArea, ParkingSlot


# =========================================================
# HELPER - CHECK SLOT AVAILABILITY
# =========================================================

def get_slot_availability(
    parking_slots,
    booking_date,
    start_time,
    end_time
):
    """
    A slot is unavailable for the selected period only
    when a confirmed booking overlaps that period.

    Old is_occupied values are deliberately ignored
    on the user-facing parking pages.
    """

    for slot in parking_slots:

        has_booking = Booking.objects.filter(
            slot_id=slot.id,
            booking_date=booking_date,
            status='confirmed',
            start_time__lt=end_time,
            end_time__gt=start_time
        ).exists()

        # Values used by the HTML templates.
        slot.is_reserved_for_period = has_booking
        slot.is_unavailable = has_booking

        if has_booking:
            slot.display_status = 'Occupied'
        else:
            slot.display_status = 'Available'

    return parking_slots


# =========================================================
# HELPER - READ SELECTED DATE, TIME AND DURATION
# =========================================================

def get_selected_period(request):

    today = timezone.localdate()

    now = timezone.localtime().time().replace(
        second=0,
        microsecond=0,
        tzinfo=None
    )

    date_value = request.GET.get(
        'booking_date',
        today.isoformat()
    )

    time_value = request.GET.get(
        'start_time',
        now.strftime('%H:%M')
    )

    duration_value = request.GET.get(
        'duration',
        '1'
    )

    try:
        booking_date = datetime.strptime(
            date_value,
            '%Y-%m-%d'
        ).date()

        start_time = datetime.strptime(
            time_value,
            '%H:%M'
        ).time()

        duration = int(duration_value)

        if duration < 1 or duration > 5:
            raise ValueError

        if booking_date < today:
            raise ValueError

        start_datetime = datetime.combine(
            booking_date,
            start_time
        )

        end_datetime = start_datetime + timedelta(
            hours=duration
        )

        # Bookings cannot cross midnight.
        if end_datetime.date() != booking_date:
            raise ValueError

        # Do not allow selecting a past time today.
        if (
            booking_date == today
            and start_datetime < datetime.combine(today, now)
        ):
            raise ValueError

    except (ValueError, TypeError):

        # Use today's current time and a one-hour duration
        # when the submitted filters are invalid.
        booking_date = today
        start_time = now
        duration = 1

        start_datetime = datetime.combine(
            booking_date,
            start_time
        )

        end_datetime = start_datetime + timedelta(
            hours=duration
        )

        if end_datetime.date() != booking_date:
            start_time = datetime.min.time()

            start_datetime = datetime.combine(
                booking_date,
                start_time
            )

            end_datetime = start_datetime + timedelta(
                hours=duration
            )

    return {
        'booking_date': booking_date,
        'start_time': start_time,
        'end_time': end_datetime.time(),
        'selected_date': booking_date.isoformat(),
        'selected_time': start_time.strftime('%H:%M'),
        'selected_duration': str(duration),
    }


# =========================================================
# USER - PARKING AREA LIST
# =========================================================

def parking_area_user(request):

    search = request.GET.get(
        'search',
        ''
    ).strip()

    period = get_selected_period(request)

    parking_areas = ParkingArea.objects.filter(
        is_active=True
    )

    if search:
        parking_areas = parking_areas.filter(
            Q(name__icontains=search) |
            Q(location__icontains=search)
        )

    for area in parking_areas:

        active_slots = list(
            ParkingSlot.objects.filter(
                area=area,
                is_active=True
            )
        )

        get_slot_availability(
            active_slots,
            period['booking_date'],
            period['start_time'],
            period['end_time']
        )

        # Count slots using booking-based availability.
        area.available_slots = sum(
            1
            for slot in active_slots
            if not slot.is_unavailable
        )

        area.occupied_slots = sum(
            1
            for slot in active_slots
            if slot.is_unavailable
        )

        area.total_slots = len(active_slots)

        # Determine whether the area contains free or paid slots.
        slot_types = [
            str(slot.slot_type).lower()
            for slot in active_slots
        ]

        if 'paid' in slot_types and 'free' in slot_types:
            area.parking_type = 'Free & Paid'

        elif 'paid' in slot_types:
            area.parking_type = 'Paid'

        elif 'free' in slot_types:
            area.parking_type = 'Free'

        else:
            area.parking_type = 'Parking'

    context = {
        'parking_areas': parking_areas,
        'search': search,
        **period,
    }

    return render(
        request,
        'parking/parking_area_user.html',
        context
    )


# =========================================================
# USER - PARKING AREA DETAILS AND SLOTS
# =========================================================

def parking_area_detail_user(request, area_id):

    parking_area = get_object_or_404(
        ParkingArea,
        id=area_id,
        is_active=True
    )

    period = get_selected_period(request)

    parking_slots = list(
        ParkingSlot.objects.filter(
            area=parking_area,
            is_active=True
        ).order_by('id')
    )

    get_slot_availability(
        parking_slots,
        period['booking_date'],
        period['start_time'],
        period['end_time']
    )

    available_slots = sum(
        1
        for slot in parking_slots
        if not slot.is_unavailable
    )

    occupied_slots = sum(
        1
        for slot in parking_slots
        if slot.is_unavailable
    )

    context = {
        'parking_area': parking_area,
        'parking_slots': parking_slots,
        'available_slots': available_slots,
        'occupied_slots': occupied_slots,
        **period,
    }

    return render(
        request,
        'parking/parking_area_detail_user.html',
        context
    )


# =========================================================
# ADMIN - PARKING AREA LIST
# =========================================================

def parking_area_list(request):

    parking_areas = ParkingArea.objects.all()

    for area in parking_areas:

        active_slots = ParkingSlot.objects.filter(
            area=area,
            is_active=True
        )

        area.available_slots = active_slots.filter(
            is_occupied=False
        ).count()

        area.occupied_slots = active_slots.filter(
            is_occupied=True
        ).count()

    return render(
        request,
        'parking/parking_area_list.html',
        {
            'parking_areas': parking_areas
        }
    )


# =========================================================
# ADMIN - PARKING AREA DETAILS
# =========================================================

def parking_area_detail(request, area_id):

    parking_area = get_object_or_404(
        ParkingArea,
        id=area_id
    )

    parking_slots = ParkingSlot.objects.filter(
        area=parking_area
    )

    available_slots = parking_slots.filter(
        is_occupied=False
    ).count()

    occupied_slots = parking_slots.filter(
        is_occupied=True
    ).count()

    return render(
        request,
        'parking/parking_area_detail.html',
        {
            'parking_area': parking_area,
            'parking_slots': parking_slots,
            'available_slots': available_slots,
            'occupied_slots': occupied_slots
        }
    )


# =========================================================
# ADMIN - ADD PARKING AREA
# =========================================================

def add_parking_area(request):

    if request.method == 'POST':

        name = request.POST.get(
            'name',
            ''
        ).strip()

        location = request.POST.get(
            'location',
            ''
        ).strip()

        total_slots = request.POST.get(
            'total_slots',
            ''
        ).strip()

        if not name or not location:
            return render(
                request,
                'parking/add_parking_area.html',
                {
                    'error': 'Name and location are required.'
                }
            )

        try:
            total_slots = int(total_slots)

        except (ValueError, TypeError):
            total_slots = 0

        if total_slots < 1:
            return render(
                request,
                'parking/add_parking_area.html',
                {
                    'error': 'Total slots must be at least 1.'
                }
            )

        ParkingArea.objects.create(
            name=name,
            location=location,
            total_slots=total_slots
        )

        return redirect('parking_area_list')

    return render(
        request,
        'parking/add_parking_area.html'
    )


# =========================================================
# ADMIN - LIST PARKING SLOTS
# =========================================================

def parking_slot_list(request, area_id):

    parking_area = get_object_or_404(
        ParkingArea,
        id=area_id
    )

    parking_slots = ParkingSlot.objects.filter(
        area=parking_area
    ).order_by('id')

    return render(
        request,
        'parking/parking_slot_list.html',
        {
            'parking_area': parking_area,
            'parking_slots': parking_slots
        }
    )


# =========================================================
# ADMIN - ADD PARKING SLOT
# =========================================================

def add_parking_slot(request, area_id):

    parking_area = get_object_or_404(
        ParkingArea,
        id=area_id
    )

    if request.method == 'POST':

        slot_number = request.POST.get(
            'slot_number',
            ''
        ).strip()

        slot_type = request.POST.get(
            'slot_type',
            ''
        ).strip()

        if not slot_number:
            return render(
                request,
                'parking/add_parking_slot.html',
                {
                    'parking_area': parking_area,
                    'error': 'Slot number is required.'
                }
            )

        if slot_type not in ['Free', 'Paid']:
            return render(
                request,
                'parking/add_parking_slot.html',
                {
                    'parking_area': parking_area,
                    'error': 'Please select a valid slot type.'
                }
            )

        if ParkingSlot.objects.filter(
            area=parking_area,
            slot_number=slot_number
        ).exists():

            return render(
                request,
                'parking/add_parking_slot.html',
                {
                    'parking_area': parking_area,
                    'error': (
                        'This slot number already exists '
                        'in this parking area.'
                    )
                }
            )

        ParkingSlot.objects.create(
            area=parking_area,
            slot_number=slot_number,
            slot_type=slot_type
        )

        return redirect(
            'parking_slot_list',
            area_id=area_id
        )

    return render(
        request,
        'parking/add_parking_slot.html',
        {
            'parking_area': parking_area
        }
    )


# =========================================================
# ADMIN - EDIT PARKING SLOT
# =========================================================

def edit_parking_slot(request, area_id, slot_id):

    parking_area = get_object_or_404(
        ParkingArea,
        id=area_id
    )

    parking_slot = get_object_or_404(
        ParkingSlot,
        id=slot_id,
        area=parking_area
    )

    if request.method == 'POST':

        slot_number = request.POST.get(
            'slot_number',
            ''
        ).strip()

        slot_type = request.POST.get(
            'slot_type',
            ''
        ).strip()

        if not slot_number:
            return render(
                request,
                'parking/edit_parking_slot.html',
                {
                    'parking_area': parking_area,
                    'parking_slot': parking_slot,
                    'error': 'Slot number is required.'
                }
            )

        if slot_type not in ['Free', 'Paid']:
            return render(
                request,
                'parking/edit_parking_slot.html',
                {
                    'parking_area': parking_area,
                    'parking_slot': parking_slot,
                    'error': 'Please select a valid slot type.'
                }
            )

        duplicate_slot = ParkingSlot.objects.filter(
            area=parking_area,
            slot_number=slot_number
        ).exclude(
            id=slot_id
        ).exists()

        if duplicate_slot:
            return render(
                request,
                'parking/edit_parking_slot.html',
                {
                    'parking_area': parking_area,
                    'parking_slot': parking_slot,
                    'error': (
                        'This slot number already exists '
                        'in this parking area.'
                    )
                }
            )

        parking_slot.slot_number = slot_number
        parking_slot.slot_type = slot_type
        parking_slot.save()

        return redirect(
            'parking_slot_list',
            area_id=area_id
        )

    return render(
        request,
        'parking/edit_parking_slot.html',
        {
            'parking_area': parking_area,
            'parking_slot': parking_slot
        }
    )


# =========================================================
# ADMIN - EDIT PARKING AREA
# =========================================================

def edit_parking_area(request, area_id):

    parking_area = get_object_or_404(
        ParkingArea,
        id=area_id
    )

    if request.method == 'POST':

        name = request.POST.get(
            'name',
            ''
        ).strip()

        location = request.POST.get(
            'location',
            ''
        ).strip()

        total_slots = request.POST.get(
            'total_slots',
            ''
        ).strip()

        if not name or not location:
            return render(
                request,
                'parking/edit_parking_area.html',
                {
                    'parking_area': parking_area,
                    'error': 'Name and location are required.'
                }
            )

        try:
            total_slots = int(total_slots)

        except (ValueError, TypeError):
            total_slots = 0

        if total_slots < 1:
            return render(
                request,
                'parking/edit_parking_area.html',
                {
                    'parking_area': parking_area,
                    'error': 'Total slots must be at least 1.'
                }
            )

        parking_area.name = name
        parking_area.location = location
        parking_area.total_slots = total_slots
        parking_area.save()

        return redirect('parking_area_list')

    return render(
        request,
        'parking/edit_parking_area.html',
        {
            'parking_area': parking_area
        }
    )
