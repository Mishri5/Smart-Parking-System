from django.contrib import admin

from .models import ParkingArea, ParkingSlot


admin.site.register(ParkingArea)
admin.site.register(ParkingSlot)