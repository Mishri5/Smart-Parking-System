from django.contrib import admin

# Register your models here.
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
    )

    search_fields = (
        'payment_id',
        'user_email',
    )