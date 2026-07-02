import urllib.request
from urllib.error import HTTPError
try:
	resp = urllib.request.urlopen('http://127.0.0.1:8000/', timeout=5)
	body = resp.read()
	print('status', resp.getcode())
	print('content-type', resp.getheader('Content-Type'))
	print(body[:1000].decode('utf-8', errors='replace'))
except HTTPError as e:
	data = e.read()
	print('HTTPError', e.code)
	print('content-type', e.headers.get('Content-Type'))
	print(data.decode('utf-8', errors='replace')[:2000])
