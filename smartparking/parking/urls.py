from django.urls import path

from .views import (
    parking_area_user,
    parking_area_detail_user,
    parking_area_list,
    parking_area_detail,
    add_parking_area,
)


urlpatterns = [

    # =====================================================
    # USER PARKING
    # =====================================================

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


    # =====================================================
    # ADMIN PARKING
    # =====================================================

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
        '<int:area_id>/',
        parking_area_detail,
        name='parking_area_detail'
    ),
]