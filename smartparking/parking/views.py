from django.shortcuts import render, get_object_or_404

from .models import ParkingArea, ParkingSlot


# =========================================================
# USER - PARKING AREA LIST
# =========================================================

def parking_area_user(request):

    search = request.GET.get('search', '').strip()

    # Only active parking areas
    parking_areas = ParkingArea.objects.filter(
        is_active=True
    )

    # Search by parking name or location
    if search:

        parking_areas = parking_areas.filter(
            name__icontains=search
        ) | parking_areas.filter(
            location__icontains=search
        )

    # Calculate information for every parking area
    for area in parking_areas:

        # Available slots
        area.available_slots = ParkingSlot.objects.filter(
            area=area,
            is_active=True,
            is_occupied=False
        ).count()

        # Occupied slots
        area.occupied_slots = ParkingSlot.objects.filter(
            area=area,
            is_active=True,
            is_occupied=True
        ).count()

        # Total slots
        # Count the actual slots available in ParkingSlot table
        area.total_slots = ParkingSlot.objects.filter(
            area=area,
            is_active=True
        ).count()

        # Find parking type
        slot_types = ParkingSlot.objects.filter(
            area=area,
            is_active=True
        ).values_list(
            'slot_type',
            flat=True
        )

        slot_types = [
            str(slot_type).lower()
            for slot_type in slot_types
        ]

        if 'paid' in slot_types and 'free' in slot_types:
            area.parking_type = 'Free & Paid'

        elif 'paid' in slot_types:
            area.parking_type = 'Paid'

        elif 'free' in slot_types:
            area.parking_type = 'Free'

        else:
            area.parking_type = 'Parking'

    return render(
        request,
        'parking/parking_area_user.html',
        {
            'parking_areas': parking_areas,
            'search': search
        }
    )


# =========================================================
# USER - PARKING AREA DETAIL / SLOTS
# =========================================================

def parking_area_detail_user(request, area_id):

    parking_area = get_object_or_404(
        ParkingArea,
        id=area_id,
        is_active=True
    )

    # Only active slots
    parking_slots = ParkingSlot.objects.filter(
        area=parking_area,
        is_active=True
    ).order_by('id')

    # Available slots
    available_slots = parking_slots.filter(
        is_occupied=False
    ).count()

    # Occupied slots
    occupied_slots = parking_slots.filter(
        is_occupied=True
    ).count()

    return render(
        request,
        'parking/parking_area_detail_user.html',
        {
            'parking_area': parking_area,
            'parking_slots': parking_slots,
            'available_slots': available_slots,
            'occupied_slots': occupied_slots
        }
    )


# =========================================================
# ADMIN - PARKING AREA LIST
# =========================================================

def parking_area_list(request):

    parking_areas = ParkingArea.objects.all()

    for area in parking_areas:

        area.available_slots = ParkingSlot.objects.filter(
            area=area,
            is_occupied=False
        ).count()

        area.occupied_slots = ParkingSlot.objects.filter(
            area=area,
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
# ADMIN - PARKING AREA DETAIL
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

    return render(
        request,
        'parking/add_parking_area.html'
    )