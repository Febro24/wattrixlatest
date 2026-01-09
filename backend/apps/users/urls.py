"""
URL routing for users API.
"""
from django.urls import path
from django.contrib.auth import views as auth_views
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from .views.auth_views import signup

urlpatterns = [
    path('api-token-auth/', obtain_auth_token, name='api-token-auth'),
    path('signup/', signup, name='signup'),
]

