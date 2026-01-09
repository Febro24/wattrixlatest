"""
URL routing for energy trading API.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ProsumerViewSet, EnergyDataViewSet,
    EnergyListingViewSet, TransactionViewSet,
    EnergyRequestView
)

router = DefaultRouter()
router.register(r'prosumers', ProsumerViewSet, basename='prosumer')
router.register(r'energy-data', EnergyDataViewSet, basename='energy-data')
router.register(r'listings', EnergyListingViewSet, basename='listing')
router.register(r'transactions', TransactionViewSet, basename='transaction')

urlpatterns = [
    path('request/', EnergyRequestView.as_view(), name='energy-request'),
    path('listings/current-price/', EnergyListingViewSet.as_view({'get': 'current_price'}), name='current-price'),
    path('', include(router.urls)),
]

