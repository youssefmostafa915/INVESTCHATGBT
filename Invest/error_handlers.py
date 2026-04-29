# ChatGBT_INVESTING/ChatGBT_INVESTING/Invest/error_handlers.py
"""
Custom error handlers for better error messages
"""

import logging
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

logger = logging.getLogger(__name__)


def custom_404(request, exception):
    """
    Handle 404 errors - page not found
    """
    logger.warning(f"404 Error: {request.path} - {request.user}")
    return render(request, 'Invest/errors/404.html', status=404)


def custom_500(request):
    """
    Handle 500 errors - server errors
    """
    logger.error(f"500 Error: {request.path} - {request.user}")
    return render(request, 'Invest/errors/500.html', status=500)


def custom_403(request, exception):
    """
    Handle 403 errors - permission denied
    """
    logger.warning(f"403 Error: {request.path} - {request.user}")
    return render(request, 'Invest/errors/403.html', status=403)


def custom_400(request, exception):
    """
    Handle 400 errors - bad request
    """
    logger.warning(f"400 Error: {request.path} - {request.user}")
    return render(request, 'Invest/errors/400.html', status=400)


class ErrorResponseMiddleware:
    """
    Middleware to handle exceptions and log them properly
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        self.logger = logging.getLogger(__name__)
    
    def __call__(self, request):
        try:
            response = self.get_response(request)
            return response
        except Exception as e:
            self.logger.error(
                f"Unhandled Exception: {str(e)}",
                exc_info=True,
                extra={
                    'path': request.path,
                    'user': request.user,
                    'method': request.method
                }
            )
            return render(
                request,
                'Invest/errors/500.html',
                status=500
            )