from django.shortcuts import render, redirect, get_object_or_404
from .models import ParkingArea, ParkingSlot

def parking_area_user(request):

    search = request.GET.get('search', '').strip()

    parking_areas = ParkingArea.objects.filter(
        is_active=True
    )

    if search:
        parking_areas = parking_areas.filter(
            name__icontains=search
        ) | parking_areas.filter(
            location__icontains=search
        )

    for area in parking_areas:

        area.available_slots = ParkingSlot.objects.filter(
            area=area,
            is_active=True,
            is_occupied=False
        ).count()

        area.occupied_slots = ParkingSlot.objects.filter(
            area=area,
            is_active=True,
            is_occupied=True
        ).count()

        area.total_slots = ParkingSlot.objects.filter(
            area=area,
            is_active=True
        ).count()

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
    
def parking_area_detail_user(request, area_id):

    parking_area = get_object_or_404(
        ParkingArea,
        id=area_id,
        is_active=True
    )

    parking_slots = ParkingSlot.objects.filter(
        area=parking_area,
        is_active=True
    ).order_by('id')

    available_slots = parking_slots.filter(
        is_occupied=False
    ).count()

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
    
def parking_area_list(request):
    parking_areas = ParkingArea.objects.all()

    for area in parking_areas:
        area.total_slots = ParkingSlot.objects.filter(
            area=area
        ).count()

        area.available_slots = ParkingSlot.objects.filter(
            area=area,
            is_occupied=False
        ).count()

        area.occupied_slots = ParkingSlot.objects.filter(
            area=area,
            is_occupied=True
        ).count()

    return render(request, 'parking/parking_area_list.html', {
        'parking_areas': parking_areas
    })
    
def parking_area_detail(request, area_id):
    parking_area = ParkingArea.objects.get(id=area_id)
    parking_slots = ParkingSlot.objects.filter(area=parking_area)
    available_slots = parking_slots.filter(is_occupied=False).count()
    occupied_slots = parking_slots.filter(is_occupied=True).count()

    return render(request, 'parking/parking_area_detail.html', {
        'parking_area': parking_area,
        'parking_slots': parking_slots,
        'available_slots':available_slots,
        'occupied_slots':occupied_slots
    })
    
def add_parking_area(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        location = request.POST.get('location')
        total_slots = request.POST.get('total_slots')
        if not total_slots or int(total_slots) < 1:
            return render(request, 'parking/add_parking_area.html'),{
                'error':'Total slots must be atleast 1'
            }

        ParkingArea.objects.create(
            name=name,
            location=location,
            total_slots=total_slots
        )

        return redirect('parking_area_list')
    
    return render(request,'parking/add_parking_area.html')

def parking_slot_list(request, area_id):
    parking_area = ParkingArea.objects.get(id=area_id)
    parking_slots = ParkingSlot.objects.filter(area=parking_area)
    
    return render(request,'parking/parking_slot_list.html',{
        'parking_area':parking_area,
        'parking_slots':parking_slots
    })
    
def add_parking_slot(request, area_id):
    parking_area = ParkingArea.objects.get(id=area_id)
    if request.method == "POST":
        slot_number = request.POST.get('slot_number')
        slot_type = request.POST.get('slot_type')
        if slot_type not in ['Free', 'Paid']:
            return render(request, 'parking/add_parking_slot.html',{
                'parking_area':parking_area,
                'error':'Please select a valid slot type'
            })
        
        if ParkingSlot.objects.filter(
            area = parking_area,
            slot_number = slot_number
        ).exists():
            return render(request,'parking/add_parking_slot.html',{
                'parking_area':parking_area,
                'error':'This slot number already exists in this parking area'
            })
            
        ParkingSlot.objects.create(
            area = parking_area,
            slot_number = slot_number,
            slot_type = slot_type
        )    
        return redirect('parking_slot_list',area_id=area_id)

    return render(request, 'parking/add_parking_slot.html', {
        'parking_area': parking_area
    })
    
def edit_parking_slot(request, area_id, slot_id):
    parking_area = ParkingArea.objects.get(id=area_id)
    parking_slot = ParkingSlot.objects.get(
        id=slot_id,
        area=parking_area
    )
    if request.method == 'POST':
        slot_number = request.POST.get('slot_number')
        slot_type = request.POST.get('slot_type')

        parking_slot.slot_number = slot_number
        parking_slot.slot_type = slot_type
        parking_slot.save()

        return redirect('parking_slot_list', area_id=area_id)

    return render(request,'parking/edit_parking_slot.html',{
        'parking_area':parking_area,
        'parking_slot':parking_slot
    })
    
def edit_parking_area(request, area_id):
    parking_area = ParkingArea.objects.get(id=area_id)

    if request.method == 'POST':
        name = request.POST.get('name')
        location = request.POST.get('location')
        total_slots = request.POST.get('total_slots')

        if not total_slots or int(total_slots) < 1:
            return render(request, 'parking/edit_parking_area.html', {
                'parking_area': parking_area,
                'error': 'Total slots must be at least 1.'
            })

        parking_area.name = name
        parking_area.location = location
        parking_area.total_slots = total_slots
        parking_area.save()

        return redirect('parking_area_list')

    return render(request, 'parking/edit_parking_area.html', {
        'parking_area': parking_area
    })