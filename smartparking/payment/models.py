from django.db import models
class Payment(models.Model):

    PAYMENT_METHOD_CHOICES = [
        ('upi', 'UPI'),
        ('card', 'Debit / Credit Card'),
        ('cash', 'Cash'),
    ]

    STATUS_CHOICES = [
        ('successful', 'Successful'),
        ('pending', 'Pending'),
        ('failed', 'Failed'),
    ]

    payment_id = models.CharField(
        max_length=30,
        unique=True
    )

    booking = models.OneToOneField(
        'booking.Booking',
        on_delete=models.CASCADE,
        related_name='payment'
    )

    user_email = models.EmailField()

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='successful'
    )

    payment_date = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.payment_id
