from django.contrib import admin

# Register your models here.

from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user_email',
        'slot',
        'vehicle_number',
        'booking_date',
        'start_time',
        'end_time',
        'total_amount',
        'status',
        'created_at',
    )

    list_filter = (
        'status',
        'booking_date',
    )

    search_fields = (
        'user_email',
        'vehicle_number',
    )

    ordering = (
        '-created_at',
    )