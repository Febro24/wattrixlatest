"""
URL routing for energy trading API.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ProsumerViewSet, EnergyDataViewSet, EnergySimulationDataViewSet,
    EnergyListingViewSet, TransactionViewSet,
    EnergyRequestView, WalletView, WalletTransactionListView, WalletTopupView,
    TradeInvoiceView, AllDataView
)

router = DefaultRouter()
router.register(r'prosumers', ProsumerViewSet, basename='prosumer')
router.register(r'energy-data', EnergyDataViewSet, basename='energy-data')
router.register(r'simulation-data', EnergySimulationDataViewSet, basename='simulation-data')
router.register(r'listings', EnergyListingViewSet, basename='listing')
router.register(r'transactions', TransactionViewSet, basename='transaction')

urlpatterns = [
    path('all-data/', AllDataView.as_view(), name='all-data'),
    path('request/', EnergyRequestView.as_view(), name='energy-request'),
    path('listings/current-price/', EnergyListingViewSet.as_view({'get': 'current_price'}), name='current-price'),
    path('wallet/', WalletView.as_view(), name='wallet'),
    path('wallet/transactions/', WalletTransactionListView.as_view(), name='wallet-transactions'),
    path('wallet/topup/', WalletTopupView.as_view(), name='wallet-topup'),
    path('trades/<str:trade_id>/invoice/', TradeInvoiceView.as_view(), name='trade-invoice'),
    path('', include(router.urls)),
]

