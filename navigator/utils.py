"""
Utility functions for Smart Navigation API.
"""
import logging
from typing import Any, Dict, Optional

from django.core.paginator import EmptyPage, InvalidPage, Paginator
from rest_framework.response import Response

logger = logging.getLogger(__name__)


def get_paginated_response(
    queryset,
    serializer_class,
    page_size: int = 20,
    page: int = 1,
    request=None
) -> Dict[str, Any]:
    """
    Paginate a queryset and return paginated response data.
    
    Args:
        queryset: Django queryset to paginate
        serializer_class: DRF serializer class for the data
        page_size: Number of items per page
        page: Page number (1-indexed)
        request: HTTP request object for context
        
    Returns:
        Dictionary with paginated data
    """
    try:
        paginator = Paginator(queryset, page_size)
        page_obj = paginator.page(page)
    except (InvalidPage, EmptyPage):
        return {
            'count': 0,
            'next': None,
            'previous': None,
            'page': page,
            'page_size': page_size,
            'total_pages': 0,
            'results': []
        }

    serializer = serializer_class(page_obj.object_list, many=True, context={'request': request})
    
    return {
        'count': paginator.count,
        'next': f'?page={page_obj.next_page_number()}' if page_obj.has_next() else None,
        'previous': f'?page={page_obj.previous_page_number()}' if page_obj.has_previous() else None,
        'page': page_obj.number,
        'page_size': page_size,
        'total_pages': paginator.num_pages,
        'results': serializer.data
    }


def create_success_response(
    data: Optional[Dict[str, Any]] = None,
    message: str = 'Operation successful',
    status_code: int = 200
) -> Dict[str, Any]:
    """
    Create a standardized success response.
    
    Args:
        data: Response data
        message: Success message
        status_code: HTTP status code
        
    Returns:
        Response dictionary
    """
    return {
        'success': True,
        'code': 'success',
        'message': message,
        'data': data,
        'status_code': status_code
    }


def create_error_response(
    message: str = 'An error occurred',
    code: str = 'error',
    errors: Optional[Dict[str, Any]] = None,
    status_code: int = 400
) -> Dict[str, Any]:
    """
    Create a standardized error response.
    
    Args:
        message: Error message
        code: Error code
        errors: Detailed error information
        status_code: HTTP status code
        
    Returns:
        Response dictionary
    """
    return {
        'success': False,
        'code': code,
        'message': message,
        'errors': errors,
        'status_code': status_code
    }


def log_api_call(
    method: str,
    endpoint: str,
    user: str = 'anonymous',
    status_code: int = 200,
    duration_ms: float = 0,
    extra_data: Optional[Dict[str, Any]] = None
):
    """
    Log an API call with structured information.
    
    Args:
        method: HTTP method
        endpoint: API endpoint
        user: User making the request
        status_code: Response status code
        duration_ms: Request duration in milliseconds
        extra_data: Additional data to log
    """
    log_data = {
        'method': method,
        'endpoint': endpoint,
        'user': user,
        'status_code': status_code,
        'duration_ms': duration_ms,
    }
    
    if extra_data:
        log_data.update(extra_data)
    
    log_level = 'warning' if status_code >= 400 else 'info'
    getattr(logger, log_level)(
        f'{method} {endpoint} - {status_code}',
        extra=log_data
    )


def validate_room_pair(room_id1: int, room_id2: int) -> Optional[str]:
    """
    Validate that two room IDs are valid and different.
    
    Args:
        room_id1: First room ID
        room_id2: Second room ID
        
    Returns:
        Error message if validation fails, None otherwise
    """
    if room_id1 == room_id2:
        return 'Source and destination rooms must be different'
    
    if not isinstance(room_id1, int) or not isinstance(room_id2, int):
        return 'Room IDs must be integers'
    
    if room_id1 <= 0 or room_id2 <= 0:
        return 'Room IDs must be positive integers'
    
    return None


def format_navigation_path(path: list, rooms_map: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format navigation path with room details.
    
    Args:
        path: List of room names in the path
        rooms_map: Dictionary mapping room names to room details
        
    Returns:
        Formatted path with room information
    """
    formatted_path = []
    
    for i, room_name in enumerate(path):
        room_info = {
            'step': i + 1,
            'room_name': room_name,
            'room_details': rooms_map.get(room_name, {}),
        }
        
        # Add direction information if there's a next step
        if i < len(path) - 1:
            next_room = path[i + 1]
            room_info['next_room'] = next_room
        
        formatted_path.append(room_info)
    
    return {
        'total_steps': len(path),
        'path': formatted_path
    }


def sanitize_input(value: str, max_length: int = 255) -> str:
    """
    Sanitize string input.
    
    Args:
        value: Input string
        max_length: Maximum allowed length
        
    Returns:
        Sanitized string
    """
    if not isinstance(value, str):
        return str(value)[:max_length]
    
    # Strip whitespace
    sanitized = value.strip()
    
    # Limit length
    sanitized = sanitized[:max_length]
    
    # Remove potentially dangerous characters
    dangerous_chars = '<script', 'onclick', 'onload'
    for char in dangerous_chars:
        sanitized = sanitized.replace(char, '')
    
    return sanitized
