from django.shortcuts import render
from .models import ParkingArea, ParkingSlot


def parking_area_list(request):
    parking_areas = ParkingArea.objects.all()
    for area in parking_areas:
        area.available_slots = ParkingSlot.objects.filter(
            area = area,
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
    available_alots = parking_slots.filter(is_occupied=False).count()
    occupied_slots = parking_slots.filter(is_occupied=True).count()

    return render(request, 'parking/parking_area_detail.html', {
        'parking_area': parking_area,
        'parking_slots': parking_slots,
        'available_slots':available_alots,
        'occupied_slots':occupied_slots
    })
    
def add_parking_area(request):
    return render(request,'parking/add_parking_area.html')