from django.shortcuts import render, redirect
from .models import Booking


def admin_booking_list(request):
    bookings = Booking.objects.select_related(
        'slot',
        'slot__area'
    ).order_by('-created_at')

    return render(request, 'booking/admin_booking_list.html', {
        'bookings': bookings
    })

def update_booking_status(request, booking_id):

    if request.method == 'POST':

        booking = Booking.objects.select_related(
            'slot'
        ).get(id=booking_id)

        action = request.POST.get('action')

        if action == 'check_in':

            booking.slot.is_occupied = True
            booking.slot.save()

            booking.status = 'confirmed'
            booking.save()

        elif action == 'check_out':

            booking.slot.is_occupied = False
            booking.slot.save()

            booking.status = 'completed'
            booking.save()

        else:

            new_status = request.POST.get('status')

            if new_status in [
                'confirmed',
                'completed',
                'cancelled'
            ]:
                booking.status = new_status
                booking.save()

    return redirect('admin_booking_list')