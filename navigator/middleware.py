"""
Custom middleware for Smart Navigation API.
"""
import json
import logging
import time
from typing import Callable

from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)


class CustomExceptionMiddleware(MiddlewareMixin):
    """
    Middleware to handle uncaught exceptions and provide consistent error responses.
    """

    def process_exception(self, request, exception):
        """Process unhandled exceptions."""
        logger.error(
            f'Unhandled exception in {request.method} {request.path}',
            exc_info=True,
            extra={
                'method': request.method,
                'path': request.path,
                'user': str(request.user),
                'ip': self.get_client_ip(request),
            }
        )

        return JsonResponse(
            {
                'success': False,
                'code': 'internal_server_error',
                'message': 'An internal server error occurred',
                'errors': {}
            },
            status=500
        )

    @staticmethod
    def get_client_ip(request):
        """Extract client IP from request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class DevExceptionPrinterMiddleware(MiddlewareMixin):
    """Development middleware to print full tracebacks to the console."""
    def process_exception(self, request, exception):
        import traceback
        traceback.print_exc()
        # Do not intercept; allow Django to continue its normal exception handling
        return None


class DevRequestLoggerMiddleware(MiddlewareMixin):
    """Print basic request info and selected headers for debugging."""
    def process_request(self, request):
        try:
            print('\n--- DevRequestLoggerMiddleware: incoming request ---')
            print('path=', request.path, 'method=', request.method)
            headers = {k: v for k, v in request.META.items() if k.startswith('HTTP_')}
            # Print a small subset of headers
            for k in ['HTTP_HOST', 'HTTP_USER_AGENT', 'HTTP_ACCEPT', 'HTTP_ACCEPT_ENCODING', 'CONTENT_TYPE']:
                if k in request.META:
                    print(k, '=', request.META[k])
            print('REMOTE_ADDR =', request.META.get('REMOTE_ADDR'))
            print('--- end request ---\n')
        except Exception:
            pass
        return None


class RequestLoggingMiddleware(MiddlewareMixin):
    """
    Middleware to log request/response information.
    """

    def process_request(self, request):
        """Log incoming requests."""
        request.start_time = time.time()
        
        # Skip logging static files and health checks
        if request.path.startswith(('/static/', '/health')):
            return None
            
        logger.info(
            f'Request: {request.method} {request.path}',
            extra={
                'method': request.method,
                'path': request.path,
                'user': str(request.user),
                'ip': self._get_client_ip(request),
            }
        )
        return None

    def process_response(self, request, response):
        """Log response information."""
        if request.path.startswith(('/static/', '/health')):
            return response

        # Calculate request duration
        if hasattr(request, 'start_time'):
            duration = time.time() - request.start_time
        else:
            duration = 0

        logger.info(
            f'Response: {request.method} {request.path} {response.status_code}',
            extra={
                'method': request.method,
                'path': request.path,
                'status_code': response.status_code,
                'duration_ms': duration * 1000,
            }
        )
        return response

    @staticmethod
    def _get_client_ip(request):
        """Extract client IP from request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class SecurityHeadersMiddleware(MiddlewareMixin):
    """
    Middleware to add security headers to responses.
    """

    def process_response(self, request, response):
        """Add security headers."""
        # Prevent clickjacking
        response['X-Frame-Options'] = 'DENY'
        
        # Enable XSS protection
        response['X-XSS-Protection'] = '1; mode=block'
        
        # Prevent MIME type sniffing
        response['X-Content-Type-Options'] = 'nosniff'
        
        # Enable HSTS if HTTPS
        if request.is_secure():
            response['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains; preload'
        
        return response
