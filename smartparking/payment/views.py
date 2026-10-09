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


def payment_history(request):

    if not request.user.is_authenticated:
        return render(request, 'accounts/login.html')

    payments = Payment.objects.filter(
        user_email=request.user.email
    ).select_related(
        'booking',
        'booking__slot',
        'booking__slot__area'
    ).order_by('-payment_date')

    return render(
        request,
        'payment/payment_history.html',
        {
            'payments': payments
        }
    )
