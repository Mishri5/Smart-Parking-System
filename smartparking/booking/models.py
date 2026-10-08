from django.db import models
class Booking(models.Model):

    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    user_email = models.EmailField()

    slot = models.ForeignKey(
        'parking.ParkingSlot',
        on_delete=models.CASCADE
    )

    vehicle_number = models.CharField(
        max_length=20
    )

    booking_date = models.DateField()

    start_time = models.TimeField()

    end_time = models.TimeField()

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='confirmed'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.user_email} - {self.slot.slot_number}"
    
    
