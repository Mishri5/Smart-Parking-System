from django.shortcuts import render, redirect
from django.contrib.auth import logout
from django.utils import timezone
from django.db.models import Sum
from datetime import timedelta
from accounts.models import User
from parking.models import ParkingArea, ParkingSlot
from .models import Payment


def home(request):
    return render(request, 'core/home.html')
def admin_dashboard(request):
    total_users = User.objects.count()
    total_parking_areas = ParkingArea.objects.count()
    available_slots = ParkingSlot.objects.filter(is_occupied=False).count()
    occupied_slots = ParkingSlot.objects.filter(is_occupied=True).count()
    total_slots = ParkingSlot.objects.count()
    
    occupancy_percentage = (
    (occupied_slots / total_slots) * 100
    if total_slots else 0
)

    today = timezone.localdate()

    today_revenue = Payment.objects.filter(
        payment_date__date=today
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0
    
    total_revenue = Payment.objects.aggregate(
    total=Sum('amount')
)['total'] or 0

    max_revenue = 0
    revenue_data = []

    for days_ago in range(6, -1, -1):
        date = today - timedelta(days=days_ago)

        revenue = Payment.objects.filter(
            payment_date__date=date
        ).aggregate(
            total=Sum('amount')
        )['total'] or 0

        if revenue > max_revenue:
            max_revenue = revenue

        revenue_data.append({
            'date': date.strftime('%d %b'),
            'amount': float(revenue)
        })

    for item in revenue_data:
        item['height'] = (
            ( item['amount'] / float(max_revenue)) * 100
            if max_revenue else 0
        )

    return render(request, 'core/admin_dashboard.html', {
        'total_users': total_users,
        'total_parking_areas': total_parking_areas,
        'available_slots': available_slots,
        'occupied_slots': occupied_slots,
        'today_revenue': today_revenue,
        'total_revenue': total_revenue,
        'revenue_data': revenue_data,
        'occupancy_percentage': occupancy_percentage,
    })
def logout_view(request):
    logout(request)
    return redirect('login')

def admin_profile(request):
    return render(request, 'core/admin_profile.html')

def reports_analytics(request):
    today = timezone.localdate()

    today_revenue = Payment.objects.filter(
        payment_date__date=today
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0
    
    total_revenue = Payment.objects.aggregate(
        total=Sum('amount')
    )['total'] or 0
    
    revenue_data = []

    for days_ago in range(6, -1, -1):
        date = today - timedelta(days=days_ago)

        revenue = Payment.objects.filter(
            payment_date__date=date
        ).aggregate(
            total=Sum('amount')
        )['total'] or 0

        revenue_data.append({
            'date': date.strftime('%d %b'),
            'amount': float(revenue)
        })
        
        
        
        available_slots = ParkingSlot.objects.filter(
        is_occupied=False
    ).count()

    occupied_slots = ParkingSlot.objects.filter(
        is_occupied=True
    ).count()

    total_slots = ParkingSlot.objects.count()

    occupancy_percentage = (
        (occupied_slots / total_slots) * 100
        if total_slots else 0
    )

    return render(request, 'core/reports_analytics.html', {
        'today_revenue': today_revenue,
        'total_revenue': total_revenue,
        'revenue_data': revenue_data,
        'occupancy_percentage': occupancy_percentage,
        'available_slots': available_slots,
        'occupied_slots': occupied_slots,
    })