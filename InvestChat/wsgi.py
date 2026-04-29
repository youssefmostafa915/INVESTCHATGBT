"""
WSGI config for InvestChat project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/4.2/howto/deployment/wsgi/
"""

import os
import logging.config
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'InvestChat.settings')

# Initialize logging before creating application
from django.conf import settings
if hasattr(settings, 'LOGGING'):
    logging.config.dictConfig(settings.LOGGING)

application = get_wsgi_application()