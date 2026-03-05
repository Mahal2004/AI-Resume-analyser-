"""
WSGI config for resume_portal_project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'resume_portal_project.settings')

application = get_wsgi_application()