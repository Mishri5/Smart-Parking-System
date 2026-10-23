
from django.contrib import admin

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):

    list_display = (
        'payment_id',
        'booking',
        'user_email',
        'payment_method',
        'amount',
        'status',
        'payment_date',
    )

    list_filter = (
        'payment_method',
        'status',
        'payment_date',
    )

    search_fields = (
        'payment_id',
        'user_email',
        'booking__vehicle_number',
    )

    ordering = ('-payment_date',)
