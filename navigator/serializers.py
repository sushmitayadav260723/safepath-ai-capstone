"""
Serializers for Smart Navigation API.
"""
from rest_framework import serializers

from .models import Connection, Floor, Room


class FloorSerializer(serializers.ModelSerializer):
    """Serializer for Floor model."""
    room_count = serializers.SerializerMethodField()

    class Meta:
        model = Floor
        fields = ['id', 'floor_number', 'floor_name', 'room_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_room_count(self, obj) -> int:
        """Get the number of rooms on this floor."""
        return obj.rooms.filter(deleted_at__isnull=True).count()


class RoomListSerializer(serializers.ModelSerializer):
    """Serializer for Room list view."""
    floor_name = serializers.CharField(source='floor.floor_name', read_only=True)

    class Meta:
        model = Room
        fields = ['id', 'room_name', 'floor', 'floor_name', 'x_coordinate', 'y_coordinate', 'created_at']
        read_only_fields = ['id', 'created_at']


class RoomDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for Room model."""
    floor_name = serializers.CharField(source='floor.floor_name', read_only=True)
    connections_count = serializers.SerializerMethodField()

    class Meta:
        model = Room
        fields = [
            'id', 'room_name', 'floor', 'floor_name', 'x_coordinate', 
            'y_coordinate', 'connections_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_connections_count(self, obj) -> int:
        """Get the total number of connections for this room."""
        return (
            obj.from_connections.filter(deleted_at__isnull=True).count() +
            obj.to_connections.filter(deleted_at__isnull=True).count()
        )


class ConnectionSerializer(serializers.ModelSerializer):
    """Serializer for Connection model."""
    from_room_name = serializers.CharField(source='from_room.room_name', read_only=True)
    to_room_name = serializers.CharField(source='to_room.room_name', read_only=True)

    class Meta:
        model = Connection
        fields = [
            'id', 'from_room', 'from_room_name', 'to_room', 'to_room_name',
            'distance', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, data):
        """Validate that from_room and to_room are different."""
        if data['from_room'] == data['to_room']:
            raise serializers.ValidationError("A room cannot connect to itself.")
        return data


class RouteSerializer(serializers.Serializer):
    """Serializer for route calculation request/response."""
    source = serializers.IntegerField(help_text="Source room ID")
    destination = serializers.IntegerField(help_text="Destination room ID")
    path = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        help_text="Calculated path from source to destination"
    )
    distance = serializers.IntegerField(
        required=False,
        help_text="Total distance for the calculated path"
    )
    found = serializers.BooleanField(
        required=False,
        help_text="Whether a path was found"
    )

    def validate_source(self, value):
        """Validate source room exists."""
        if not Room.objects.filter(id=value, deleted_at__isnull=True).exists():
            raise serializers.ValidationError("Source room does not exist.")
        return value

    def validate_destination(self, value):
        """Validate destination room exists."""
        if not Room.objects.filter(id=value, deleted_at__isnull=True).exists():
            raise serializers.ValidationError("Destination room does not exist.")
        return value

    def validate(self, data):
        """Validate that source and destination are different."""
        if data.get('source') == data.get('destination'):
            raise serializers.ValidationError(
                "Source and destination rooms must be different."
            )
        return data
