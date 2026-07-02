from django.contrib import admin

from .models import Connection
from .models import Floor
from .models import Room


@admin.register(Floor)
class FloorAdmin(admin.ModelAdmin):
    list_display = ('floor_number', 'floor_name')
    search_fields = ('floor_name',)
    ordering = ('floor_number',)


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('room_name', 'floor', 'x_coordinate', 'y_coordinate')
    list_filter = ('floor',)
    search_fields = ('room_name',)
    ordering = ('floor__floor_number', 'room_name')


@admin.register(Connection)
class ConnectionAdmin(admin.ModelAdmin):
    list_display = ('from_room', 'to_room', 'distance')
    list_filter = ('from_room__floor', 'to_room__floor')
    search_fields = ('from_room__room_name', 'to_room__room_name')