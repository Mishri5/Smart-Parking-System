
from django.urls import path

from .views import (
    parking_area_user,
    parking_area_detail_user,
    parking_area_list,
    parking_area_detail,
    add_parking_area,
    parking_slot_list,
    add_parking_slot,
    edit_parking_slot,
    edit_parking_area,
)

urlpatterns = [
    # User parking pages
    path(
        'user/',
        parking_area_user,
        name='parking_area_user'
    ),
    path(
        'user/<int:area_id>/',
        parking_area_detail_user,
        name='parking_area_detail_user'
    ),

    # Admin parking area pages
    path(
        '',
        parking_area_list,
        name='parking_area_list'
    ),
    path(
        'add/',
        add_parking_area,
        name='add_parking_area'
    ),
    path(
        '<int:area_id>/edit/',
        edit_parking_area,
        name='edit_parking_area'
    ),
    path(
        '<int:area_id>/',
        parking_area_detail,
        name='parking_area_detail'
    ),

    # Admin parking slot pages
    path(
        '<int:area_id>/slots/',
        parking_slot_list,
        name='parking_slot_list'
    ),
    path(
        '<int:area_id>/slots/add/',
        add_parking_slot,
        name='add_parking_slot'
    ),
    path(
        '<int:area_id>/slots/<int:slot_id>/edit/',
        edit_parking_slot,
        name='edit_parking_slot'
    ),
]
