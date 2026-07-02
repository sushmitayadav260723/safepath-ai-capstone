"""
Database models for Smart Navigation application.

All models include created_at and updated_at timestamps for audit trails.
Soft delete support via deleted_at field.
"""
from django.db import models


class TimestampedModel(models.Model):
    """Abstract base model with timestamp and soft delete fields."""
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True, db_index=True)

    class Meta:
        abstract = True

    def soft_delete(self):
        """Soft delete this instance."""
        from django.utils import timezone
        self.deleted_at = timezone.now()
        self.save(update_fields=['deleted_at'])

    def restore(self):
        """Restore a soft-deleted instance."""
        self.deleted_at = None
        self.save(update_fields=['deleted_at'])


class Floor(TimestampedModel):
    """Represents a floor in the building."""
    floor_number = models.IntegerField(unique=True, db_index=True)
    floor_name = models.CharField(max_length=100, db_index=True)

    class Meta:
        ordering = ['floor_number']
        verbose_name_plural = 'Floors'
        indexes = [
            models.Index(fields=['floor_number', 'deleted_at']),
            models.Index(fields=['floor_name', 'deleted_at']),
        ]

    def __str__(self) -> str:
        return self.floor_name

    def __repr__(self) -> str:
        return f'<Floor: {self.floor_number} - {self.floor_name}>'


class Room(TimestampedModel):
    """Represents a room in the building."""
    room_name = models.CharField(max_length=100, unique=True, db_index=True)

    floor = models.ForeignKey(
        Floor,
        on_delete=models.CASCADE,
        related_name='rooms',
        help_text='The floor this room belongs to'
    )

    x_coordinate = models.IntegerField(default=0, help_text='X coordinate on the floor')
    y_coordinate = models.IntegerField(default=0, help_text='Y coordinate on the floor')

    class Meta:
        ordering = ['floor', 'room_name']
        verbose_name_plural = 'Rooms'
        unique_together = [['floor', 'room_name']]
        indexes = [
            models.Index(fields=['floor', 'deleted_at']),
            models.Index(fields=['room_name', 'deleted_at']),
        ]

    def __str__(self) -> str:
        return self.room_name

    def __repr__(self) -> str:
        return f'<Room: {self.room_name} (Floor {self.floor.floor_number})>'


class Connection(TimestampedModel):
    """Represents a connection between two rooms."""
    from_room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        related_name='from_connections',
        help_text='The starting room'
    )

    to_room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        related_name='to_connections',
        help_text='The destination room'
    )

    distance = models.IntegerField(
        default=1,
        help_text='Distance between the rooms in meters'
    )

    class Meta:
        ordering = ['from_room', 'to_room']
        verbose_name_plural = 'Connections'
        unique_together = [['from_room', 'to_room']]
        indexes = [
            models.Index(fields=['from_room', 'deleted_at']),
            models.Index(fields=['to_room', 'deleted_at']),
            models.Index(fields=['from_room', 'to_room', 'deleted_at']),
        ]

    def __str__(self) -> str:
        return f'{self.from_room.room_name} → {self.to_room.room_name}'

    def __repr__(self) -> str:
        return f'<Connection: {self.from_room.room_name} -> {self.to_room.room_name} ({self.distance}m)>'