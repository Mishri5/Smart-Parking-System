from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db import connection
from django.db.models import Sum
from smartparking.booking.models import Booking
from smartparking.payment.models import Payment




def home(request):
    return render(request, 'core/user_dashboard.html')


@login_required
def user_dashboard(request):

    user = request.user
    user_email = user.email

    # -----------------------------
    # PARKING SLOT DATA
    # -----------------------------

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

    # -----------------------------
    # ACTIVE BOOKINGS
    # -----------------------------

    active_bookings = Booking.objects.filter(
        user_email=user_email,
        status='confirmed'
    ).count()

    # -----------------------------
    # TOTAL SPENT
    # -----------------------------

    total_spent = Payment.objects.filter(
        user_email=user_email,
        status='successful'
    ).aggregate(
        total=Sum('amount')
    )['total']

    if total_spent is None:
        total_spent = 0

    # -----------------------------
    # CURRENT BOOKING
    # -----------------------------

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
def profile(request):
    return render(request, 'core/profile.html')



