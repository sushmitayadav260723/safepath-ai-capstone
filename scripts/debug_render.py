import os
import sys
import traceback

# Ensure project root is on sys.path so Django settings module is importable
PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_navigation.settings')

import django
django.setup()

from django.test.client import RequestFactory
from navigator.views import home

rf = RequestFactory()
request = rf.get('/')

try:
    response = home(request)
    print('Rendered response:', type(response), getattr(response, 'status_code', None))
    # If HttpResponse, print content preview
    try:
        content = response.content.decode('utf-8')
        print(content[:1000])
    except Exception:
        pass
except Exception:
    traceback.print_exc()
    sys.exit(1)
