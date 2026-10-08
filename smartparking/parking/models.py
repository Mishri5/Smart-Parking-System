from django.db import models


class ParkingArea(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=225)
    total_slots = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'core_parkingarea'
        managed = False


class ParkingSlot(models.Model):
    area = models.ForeignKey(
        ParkingArea,
        on_delete=models.CASCADE,
        db_column='area_id'
    )
    slot_number = models.CharField(max_length=20)
    slot_type = models.CharField(max_length=10)
    is_occupied = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'core_parkingslot'
        managed = False