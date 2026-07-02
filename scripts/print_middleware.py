import os, sys
PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
os.environ.setdefault('DJANGO_SETTINGS_MODULE','smart_navigation.settings')
import importlib
settings = importlib.import_module('smart_navigation.settings')
print('DEBUG=', settings.DEBUG)
print('MIDDLEWARE=')
for i,m in enumerate(settings.MIDDLEWARE):
    print(i, m)
