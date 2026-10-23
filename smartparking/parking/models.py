
from django.db import models


class ParkingArea(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=255)
    total_slots = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'core_parkingarea'
        managed = False

    def __str__(self):
        return self.name


class ParkingSlot(models.Model):
    id = models.AutoField(primary_key=True)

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

    def __str__(self):
        return f'{self.area.name} - {self.slot_number}'
