from django.shortcuts import render, redirect
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Sum
from datetime import timedelta
from accounts.models import User
from parking.models import ParkingArea, ParkingSlot
from booking.models import Booking
from payment.models import Payment as UserPayment
from .models import Payment
from django.contrib import messages


def home(request):
    return render(request, 'core/home.html')


@login_required
def user_dashboard(request):

    # Get the currently logged-in user
    user = request.user
    user_email = user.email

    # Show a popup after returning from successful payment
    if request.GET.get('payment') == 'success':
        messages.success(
            request,
            'Payment completed successfully! '
            'Your parking booking is confirmed.'
        )

    # Total active parking slots
    total_slots = ParkingSlot.objects.filter(
        is_active=True
    ).count()

    # Available active parking slots
    available_slots = ParkingSlot.objects.filter(
        is_active=True,
        is_occupied=False
    ).count()

    # Occupied active parking slots
    occupied_slots = ParkingSlot.objects.filter(
        is_active=True,
        is_occupied=True
    ).count()

    # Total active parking areas
    total_parking_areas = ParkingArea.objects.filter(
        is_active=True
    ).count()

    # Count the user's confirmed bookings
    active_bookings = Booking.objects.filter(
        user_email=user_email,
        status='confirmed'
    ).count()

    # Calculate the user's total successful payments
    total_spent = UserPayment.objects.filter(
        user_email=user_email,
        status='successful'
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    # Find the user's next/current confirmed booking
    current_booking = Booking.objects.filter(
        user_email=user_email,
        status='confirmed'
    ).select_related(
        'slot',
        'slot__area'
    ).order_by(
        'booking_date',
        'start_time'
    ).first()

    # Render the User Dashboard with its existing data
    return render(
        request,
        'core/user_dashboard.html',
        {
            'user': user,
            'total_slots': total_slots,
            'available_slots': available_slots,
            'occupied_slots': occupied_slots,
            'total_parking_areas': total_parking_areas,
            'active_bookings': active_bookings,
            'total_spent': total_spent,
            'current_booking': current_booking,
        }
    )
    
@login_required
def admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect('user_dashboard')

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

    # Get revenue for the last 7 days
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

    # Calculate parking occupancy once, outside the revenue loop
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
    
@login_required
def profile(request):
    return render(request, 'core/profile.html')