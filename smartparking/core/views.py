
from django.shortcuts import render, redirect
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.db import connection
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta

from smartparking.accounts.models import User
from smartparking.booking.models import Booking
from smartparking.payment.models import Payment


def home(request):
    return redirect('register')


@login_required
def user_dashboard(request):
    user = request.user
    user_email = user.email

    # PARKING SLOT DATA
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) FROM core_parkingslot WHERE is_active = 1"
        )
        total_slots = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM core_parkingslot "
            "WHERE is_active = 1 AND is_occupied = 0"
        )
        available_slots = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM core_parkingslot "
            "WHERE is_active = 1 AND is_occupied = 1"
        )
        occupied_slots = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM core_parkingarea WHERE is_active = 1"
        )
        total_parking_areas = cursor.fetchone()[0]

    # ACTIVE BOOKINGS
    active_bookings = Booking.objects.filter(
        user_email=user_email,
        status='confirmed'
    ).count()

    # TOTAL SPENT
    total_spent = Payment.objects.filter(
        user_email=user_email,
        status='successful'
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    # CURRENT BOOKING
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

    # PARKING STATISTICS
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) FROM core_parkingarea WHERE is_active = 1"
        )
        total_parking_areas = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM core_parkingslot WHERE is_active = 1"
        )
        total_slots = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM core_parkingslot "
            "WHERE is_active = 1 AND is_occupied = 0"
        )
        available_slots = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM core_parkingslot "
            "WHERE is_active = 1 AND is_occupied = 1"
        )
        occupied_slots = cursor.fetchone()[0]

    occupancy_percentage = (
        (occupied_slots / total_slots) * 100
        if total_slots else 0
    )

    # REVENUE STATISTICS
    today = timezone.localdate()

    today_revenue = Payment.objects.filter(
        payment_date__date=today
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    total_revenue = Payment.objects.aggregate(
        total=Sum('amount')
    )['total'] or 0

    # LAST 7 DAYS REVENUE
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
            'amount': float(revenue),
        })

    for item in revenue_data:
        item['height'] = (
            (item['amount'] / float(max_revenue)) * 100
            if max_revenue else 0
        )

    return render(request, 'core/admin_dashboard.html', {
        'total_users': total_users,
        'total_parking_areas': total_parking_areas,
        'total_slots': total_slots,
        'available_slots': available_slots,
        'occupied_slots': occupied_slots,
        'today_revenue': today_revenue,
        'total_revenue': total_revenue,
        'revenue_data': revenue_data,
        'occupancy_percentage': occupancy_percentage,
    })


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def admin_profile(request):
    if not request.user.is_superuser:
        return redirect('user_dashboard')

    return render(request, 'core/admin_profile.html')


@login_required
def reports_analytics(request):
    if not request.user.is_superuser:
        return redirect('user_dashboard')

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
            'amount': float(revenue),
        })

    # PARKING STATISTICS
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) FROM core_parkingslot "
            "WHERE is_active = 1 AND is_occupied = 0"
        )
        available_slots = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM core_parkingslot "
            "WHERE is_active = 1 AND is_occupied = 1"
        )
        occupied_slots = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM core_parkingslot WHERE is_active = 1"
        )
        total_slots = cursor.fetchone()[0]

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
