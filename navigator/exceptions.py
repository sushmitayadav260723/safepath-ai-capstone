"""
Custom exceptions and error handling for the Smart Navigation API.
"""
import logging
from typing import Any, Dict

from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

logger = logging.getLogger(__name__)


class SmartNavigationException(Exception):
    """Base exception for Smart Navigation application."""
    pass


class InvalidPathException(SmartNavigationException):
    """Raised when path calculation fails."""
    pass


class RoomNotFoundException(SmartNavigationException):
    """Raised when a room is not found."""
    pass


class FloorNotFoundException(SmartNavigationException):
    """Raised when a floor is not found."""
    pass


class ConnectionException(SmartNavigationException):
    """Raised when connection between rooms is invalid."""
    pass


# ===== DRF API Exceptions =====

class DetailedValidationError(APIException):
    """Detailed validation error with field-level information."""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Validation error'
    default_code = 'validation_error'

    def __init__(self, detail: Dict[str, Any] = None, code: str = None):
        if code is not None:
            self.detail = {'code': code, 'detail': detail or self.default_detail}
        else:
            self.detail = detail or self.default_detail


class ResourceNotFoundException(APIException):
    """Resource not found error."""
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = 'Resource not found'
    default_code = 'not_found'


class PermissionDeniedException(APIException):
    """Permission denied error."""
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = 'You do not have permission to perform this action'
    default_code = 'permission_denied'


class ThrottledException(APIException):
    """Rate limit exceeded error."""
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    default_detail = 'Request throttled. Please retry after some time'
    default_code = 'throttled'


def custom_exception_handler(exc: Exception, context: Dict[str, Any]) -> Response:
    """
    Custom exception handler for REST framework.
    
    Provides consistent error response format across the API.
    
    Args:
        exc: The exception that was raised
        context: Additional context information
        
    Returns:
        A Response object with standardized error format
    """
    # Call REST framework's default exception handler first
    response = drf_exception_handler(exc, context)

    if response is None:
        # Log unhandled exceptions
        logger.error(
            f'Unhandled exception: {type(exc).__name__}',
            exc_info=True,
            extra={'context': context}
        )
        # Return a generic 500 error
        return Response(
            {
                'success': False,
                'code': 'internal_server_error',
                'message': 'An internal server error occurred',
                'errors': None
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    # Format successful error responses
    if response is not None:
        # Log the error
        logger.warning(
            f'{exc.__class__.__name__}: {response.data}',
            extra={'status_code': response.status_code}
        )

        # Create standardized response format
        response.data = {
            'success': False,
            'code': getattr(exc, 'code', 'error'),
            'message': str(response.data.get('detail', 'An error occurred')),
            'errors': response.data if response.status_code == 400 else None
        }

    return response
