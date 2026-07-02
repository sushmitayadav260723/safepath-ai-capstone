from django.urls import path

from . import views


urlpatterns = [
    path('', views.home, name='home'),
    path('navigate/', views.navigate, name='navigate'),
    path('api/route/', views.route_api, name='route_api'),
    path('api/v1/agent/navigate/', views.agent_navigate_api, name='agent_navigate_api'),
]
