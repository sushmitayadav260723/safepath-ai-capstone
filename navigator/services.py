"""
Service layer for business logic in Smart Navigation API.

This module contains the core business logic separated from views,
making it easier to test, maintain, and reuse.
"""
import logging
from typing import Dict, List, Optional, Tuple

from django.core.cache import cache

from .constants import (
    CACHE_BUILDING_GRAPH,
    CACHE_TIMEOUT_GRAPH,
    ERROR_PATH_NOT_FOUND,
    ERROR_ROOM_NOT_FOUND,
    MAX_PATH_LENGTH,
)
from .exceptions import (
    InvalidPathException,
    RoomNotFoundException,
)
from .graph import shortest_path
from .models import Connection, Floor, Room

logger = logging.getLogger(__name__)


class RoomService:
    """Service for room-related operations."""

    @staticmethod
    def get_room_by_id(room_id: int) -> Optional[Room]:
        """
        Get a room by ID, excluding soft-deleted rooms.
        
        Args:
            room_id: Room ID
            
        Returns:
            Room object or None if not found
        """
        try:
            return Room.objects.filter(deleted_at__isnull=True).get(id=room_id)
        except Room.DoesNotExist:
            logger.warning(f'Room with ID {room_id} not found')
            return None

    @staticmethod
    def get_room_by_name(room_name: str) -> Optional[Room]:
        """
        Get a room by name, excluding soft-deleted rooms.
        
        Args:
            room_name: Room name
            
        Returns:
            Room object or None if not found
        """
        try:
            return Room.objects.filter(deleted_at__isnull=True).get(room_name=room_name)
        except Room.DoesNotExist:
            logger.warning(f'Room with name "{room_name}" not found')
            return None

    @staticmethod
    def get_all_rooms(floor_id: Optional[int] = None) -> List[Room]:
        """
        Get all rooms, optionally filtered by floor.
        
        Args:
            floor_id: Optional floor ID to filter by
            
        Returns:
            List of Room objects
        """
        queryset = Room.objects.filter(deleted_at__isnull=True).select_related('floor')
        
        if floor_id:
            queryset = queryset.filter(floor_id=floor_id)
        
        return list(queryset.order_by('floor', 'room_name'))

    @staticmethod
    def create_room(
        room_name: str,
        floor_id: int,
        x_coordinate: int = 0,
        y_coordinate: int = 0
    ) -> Optional[Room]:
        """
        Create a new room.
        
        Args:
            room_name: Name of the room
            floor_id: ID of the floor
            x_coordinate: X coordinate
            y_coordinate: Y coordinate
            
        Returns:
            Created Room object or None if floor doesn't exist
        """
        try:
            floor = Floor.objects.get(id=floor_id)
        except Floor.DoesNotExist:
            logger.error(f'Floor with ID {floor_id} not found')
            return None

        try:
            room = Room.objects.create(
                room_name=room_name,
                floor=floor,
                x_coordinate=x_coordinate,
                y_coordinate=y_coordinate,
            )
            logger.info(f'Created room: {room_name} on floor {floor.floor_name}')
            return room
        except Exception as e:
            logger.error(f'Error creating room: {str(e)}')
            return None

    @staticmethod
    def update_room(
        room_id: int,
        **kwargs
    ) -> Optional[Room]:
        """
        Update room details.
        
        Args:
            room_id: Room ID
            **kwargs: Fields to update
            
        Returns:
            Updated Room object or None
        """
        try:
            room = Room.objects.get(id=room_id, deleted_at__isnull=True)
            
            # Only allow updating specific fields
            allowed_fields = {'room_name', 'x_coordinate', 'y_coordinate'}
            for field, value in kwargs.items():
                if field in allowed_fields:
                    setattr(room, field, value)
            
            room.save()
            logger.info(f'Updated room: {room.room_name}')
            return room
        except Room.DoesNotExist:
            logger.warning(f'Room with ID {room_id} not found for update')
            return None

    @staticmethod
    def delete_room(room_id: int) -> bool:
        """
        Soft delete a room.
        
        Args:
            room_id: Room ID
            
        Returns:
            True if successful, False otherwise
        """
        try:
            room = Room.objects.get(id=room_id, deleted_at__isnull=True)
            room.soft_delete()
            logger.info(f'Deleted room: {room.room_name}')
            return True
        except Room.DoesNotExist:
            logger.warning(f'Room with ID {room_id} not found for deletion')
            return False


class FloorService:
    """Service for floor-related operations."""

    @staticmethod
    def get_floor_by_id(floor_id: int) -> Optional[Floor]:
        """
        Get a floor by ID.
        
        Args:
            floor_id: Floor ID
            
        Returns:
            Floor object or None if not found
        """
        try:
            return Floor.objects.get(id=floor_id, deleted_at__isnull=True)
        except Floor.DoesNotExist:
            logger.warning(f'Floor with ID {floor_id} not found')
            return None

    @staticmethod
    def get_all_floors() -> List[Floor]:
        """
        Get all floors.
        
        Returns:
            List of Floor objects
        """
        return list(Floor.objects.filter(deleted_at__isnull=True).order_by('floor_number'))

    @staticmethod
    def get_floor_with_rooms(floor_id: int) -> Optional[Dict]:
        """
        Get floor with all its rooms.
        
        Args:
            floor_id: Floor ID
            
        Returns:
            Dictionary with floor and room information
        """
        try:
            floor = Floor.objects.prefetch_related('rooms').get(
                id=floor_id,
                deleted_at__isnull=True
            )
            rooms = floor.rooms.filter(deleted_at__isnull=True)
            
            return {
                'floor': floor,
                'rooms': list(rooms),
                'room_count': rooms.count()
            }
        except Floor.DoesNotExist:
            logger.warning(f'Floor with ID {floor_id} not found')
            return None


class NavigationService:
    """Service for navigation and pathfinding operations."""

    @staticmethod
    def calculate_route(
        source_room_id: int,
        destination_room_id: int
    ) -> Optional[Dict]:
        """
        Calculate the shortest path between two rooms.
        
        Args:
            source_room_id: ID of the source room
            destination_room_id: ID of the destination room
            
        Returns:
            Dictionary with path and distance, or None if path not found
            
        Raises:
            RoomNotFoundException: If either room doesn't exist
            InvalidPathException: If path calculation fails
        """
        # Validate rooms exist
        source_room = RoomService.get_room_by_id(source_room_id)
        destination_room = RoomService.get_room_by_id(destination_room_id)

        if not source_room:
            raise RoomNotFoundException(f'Source room with ID {source_room_id} not found')
        
        if not destination_room:
            raise RoomNotFoundException(
                f'Destination room with ID {destination_room_id} not found'
            )

        if source_room_id == destination_room_id:
            raise InvalidPathException('Source and destination rooms must be different')

        try:
            # Try to get cached result
            cache_key = f'route_{source_room_id}_{destination_room_id}'
            cached_result = cache.get(cache_key)
            if cached_result:
                logger.info(f'Returning cached route from {source_room.room_name} to {destination_room.room_name}')
                return cached_result

            # Calculate route using graph algorithm
            source_name = source_room.room_name
            destination_name = destination_room.room_name

            result = shortest_path(source_name, destination_name)

            if not result or not result.get('path'):
                logger.warning(
                    f'No path found from {source_name} to {destination_name}'
                )
                raise InvalidPathException(ERROR_PATH_NOT_FOUND)

            # Validate path length
            if len(result.get('path', [])) > MAX_PATH_LENGTH:
                logger.error(f'Path exceeds maximum length of {MAX_PATH_LENGTH}')
                raise InvalidPathException('Path is too long')

            # Cache the result
            cache.set(cache_key, result, timeout=600)  # 10 minutes

            logger.info(
                f'Calculated route from {source_name} to {destination_name}: {len(result["path"])} rooms'
            )
            return result

        except Exception as e:
            logger.error(f'Error calculating route: {str(e)}')
            raise InvalidPathException(f'Failed to calculate route: {str(e)}')

    @staticmethod
    def get_connections_for_room(room_id: int) -> Dict[str, List]:
        """
        Get all connections for a room (both incoming and outgoing).
        
        Args:
            room_id: Room ID
            
        Returns:
            Dictionary with incoming and outgoing connections
        """
        try:
            room = Room.objects.get(id=room_id, deleted_at__isnull=True)
            
            outgoing = list(
                Connection.objects.filter(
                    from_room=room,
                    deleted_at__isnull=True
                ).values('to_room__id', 'to_room__room_name', 'distance')
            )
            
            incoming = list(
                Connection.objects.filter(
                    to_room=room,
                    deleted_at__isnull=True
                ).values('from_room__id', 'from_room__room_name', 'distance')
            )
            
            return {
                'room_id': room_id,
                'room_name': room.room_name,
                'outgoing': outgoing,
                'incoming': incoming,
                'total_connections': len(outgoing) + len(incoming)
            }
        except Room.DoesNotExist:
            logger.warning(f'Room with ID {room_id} not found')
            return None

    @staticmethod
    def rebuild_graph_cache():
        """Rebuild the building graph cache."""
        try:
            # Get all active connections
            connections = Connection.objects.filter(deleted_at__isnull=True).values_list(
                'from_room__room_name', 'to_room__room_name', 'distance'
            )
            
            # Store in cache
            cache.set(CACHE_BUILDING_GRAPH, list(connections), CACHE_TIMEOUT_GRAPH)
            logger.info(f'Rebuilt graph cache with {len(list(connections))} connections')
            return True
        except Exception as e:
            logger.error(f'Error rebuilding graph cache: {str(e)}')
            return False
