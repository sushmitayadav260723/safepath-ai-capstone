import os, sys, traceback
PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
os.environ.setdefault('DJANGO_SETTINGS_MODULE','smart_navigation.settings')
import django
django.setup()

from django.test import Client
c = Client()
try:
    r = c.get('/')
    print('status_code=', r.status_code)
    print('content=', r.content[:1000])
except Exception:
    traceback.print_exc()
