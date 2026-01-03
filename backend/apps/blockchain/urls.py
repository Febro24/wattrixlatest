"""
URL routing for blockchain API.
"""
from django.urls import path
from .views import (
    blockchain_status,
    get_prosumer_blockchain_id,
    get_listing,
    get_transaction,
)

urlpatterns = [
    path('status/', blockchain_status, name='blockchain-status'),
    path('prosumer-id/', get_prosumer_blockchain_id, name='prosumer-blockchain-id'),
    path('listings/<int:listing_id>/', get_listing, name='get-listing'),
    path('transactions/<int:transaction_id>/', get_transaction, name='get-transaction'),
]

