from django.shortcuts import render
from .models import Payment

def admin_payment_list(request):
    payments = Payment.objects.select_related(
        'booking',
        'booking__slot',
        'booking__slot__area'
    ).order_by('-payment_date')

    return render(request, 'payment/admin_payment_list.html', {
        'payments': payments
    })
