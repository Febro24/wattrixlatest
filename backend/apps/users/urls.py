"""
URL routing for users API.
"""
from django.urls import path
from django.contrib.auth import views as auth_views
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from .views.auth_views import signup, login_metamask, metamask_message, link_wallet, delete_account

urlpatterns = [
    path('api-token-auth/', obtain_auth_token, name='api-token-auth'),
    path('signup/', signup, name='signup'),
    path('login/metamask/', login_metamask, name='login-metamask'),
    path('login/metamask/message/', metamask_message, name='metamask-message'),
    path('link-wallet/', link_wallet, name='link-wallet'),
    path('delete-account/', delete_account, name='delete-account'),
]


