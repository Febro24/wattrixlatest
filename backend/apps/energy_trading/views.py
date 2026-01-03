"""
API views for energy trading.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Q, Count
from django.utils import timezone
from datetime import timedelta
from .models import Prosumer, EnergyData, EnergyListing, Transaction
from .serializers import (
    ProsumerSerializer, EnergyDataSerializer, EnergyDataCreateSerializer,
    EnergyListingSerializer, EnergyListingCreateSerializer, TransactionSerializer
)


class ProsumerViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing prosumers.
    """
    queryset = Prosumer.objects.filter(is_active=True).select_related('user')
    serializer_class = ProsumerSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        """Get statistics for a specific prosumer."""
        prosumer = self.get_object()
        
        # Get recent energy data (last 30 days)
        thirty_days_ago = timezone.now() - timedelta(days=30)
        recent_data = EnergyData.objects.filter(
            prosumer=prosumer,
            timestamp__gte=thirty_days_ago
        )
        
        stats = {
            'prosumer_id': prosumer.id,
            'total_energy_generated': float(prosumer.total_energy_generated),
            'total_energy_consumed': float(prosumer.total_energy_consumed),
            'total_energy_sold': float(prosumer.total_energy_sold),
            'total_energy_bought': float(prosumer.total_energy_bought),
            'recent_generated': float(recent_data.aggregate(Sum('energy_generated'))['energy_generated__sum'] or 0),
            'recent_consumed': float(recent_data.aggregate(Sum('energy_consumed'))['energy_consumed__sum'] or 0),
            'active_listings': prosumer.listings.filter(is_active=True).count(),
            'total_transactions': Transaction.objects.filter(
                Q(buyer=prosumer) | Q(seller=prosumer)
            ).count(),
        }
        
        return Response(stats)


class EnergyDataViewSet(viewsets.ModelViewSet):
    """
    ViewSet for energy generation and consumption data.
    """
    serializer_class = EnergyDataSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = EnergyData.objects.select_related('prosumer__user').all()
        
        # Filter by prosumer if provided
        prosumer_id = self.request.query_params.get('prosumer_id', None)
        if prosumer_id:
            queryset = queryset.filter(prosumer_id=prosumer_id)
        
        # Filter by date range
        start_date = self.request.query_params.get('start_date', None)
        end_date = self.request.query_params.get('end_date', None)
        if start_date:
            queryset = queryset.filter(timestamp__gte=start_date)
        if end_date:
            queryset = queryset.filter(timestamp__lte=end_date)
        
        return queryset
    
    def get_serializer_class(self):
        if self.action == 'create':
            return EnergyDataCreateSerializer
        return EnergyDataSerializer
    
    @action(detail=False, methods=['post'])
    def bulk_create(self, request):
        """Create multiple energy data entries at once."""
        serializer = EnergyDataCreateSerializer(data=request.data, many=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get summary statistics for energy data."""
        queryset = self.get_queryset()
        
        # Aggregate statistics
        summary = queryset.aggregate(
            total_generated=Sum('energy_generated'),
            total_consumed=Sum('energy_consumed'),
            total_surplus=Sum('energy_surplus'),
            count=Count('id')
        )
        
        return Response({
            'total_generated': float(summary['total_generated'] or 0),
            'total_consumed': float(summary['total_consumed'] or 0),
            'total_surplus': float(summary['total_surplus'] or 0),
            'total_records': summary['count'] or 0,
        })


class EnergyListingViewSet(viewsets.ModelViewSet):
    """
    ViewSet for energy listings.
    """
    serializer_class = EnergyListingSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = EnergyListing.objects.select_related('prosumer__user').all()
        
        # Filter active listings by default
        active_only = self.request.query_params.get('active_only', 'true')
        if active_only.lower() == 'true':
            queryset = queryset.filter(is_active=True, available_amount__gt=0)
        
        # Filter by prosumer
        prosumer_id = self.request.query_params.get('prosumer_id', None)
        if prosumer_id:
            queryset = queryset.filter(prosumer_id=prosumer_id)
        
        return queryset
    
    def get_serializer_class(self):
        if self.action == 'create':
            return EnergyListingCreateSerializer
        return EnergyListingSerializer


class TransactionViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing transactions (read-only).
    """
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Transaction.objects.select_related(
            'listing', 'buyer__user', 'seller__user'
        ).all()
        
        # Filter by prosumer (buyer or seller)
        prosumer_id = self.request.query_params.get('prosumer_id', None)
        if prosumer_id:
            queryset = queryset.filter(
                Q(buyer_id=prosumer_id) | Q(seller_id=prosumer_id)
            )
        
        # Filter by date range
        start_date = self.request.query_params.get('start_date', None)
        end_date = self.request.query_params.get('end_date', None)
        if start_date:
            queryset = queryset.filter(timestamp__gte=start_date)
        if end_date:
            queryset = queryset.filter(timestamp__lte=end_date)
        
        return queryset

