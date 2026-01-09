"""
API views for energy trading.
"""
from rest_framework import viewsets, status, serializers
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.db.models import Sum, Q, Count, F
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from .models import Prosumer, EnergyData, EnergyListing, Transaction
from .serializers import (
    ProsumerSerializer, EnergyDataSerializer, EnergyDataCreateSerializer,
    EnergyListingSerializer, EnergyListingCreateSerializer, TransactionSerializer
)
from backend.services.trading_service import TradingService
from backend.services.pricing_service import PricingService
from backend.services.forecast_service import get_forecast_service


class ProsumerViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing prosumers.
    """
    queryset = Prosumer.objects.filter(is_active=True).select_related('user')
    serializer_class = ProsumerSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def current(self, request):
        """Get current user's prosumer profile."""
        try:
            prosumer = Prosumer.objects.get(user=request.user, is_active=True)
            serializer = self.get_serializer(prosumer)
            return Response(serializer.data)
        except Prosumer.DoesNotExist:
            return Response(
                {'error': 'No prosumer profile found for this user. Please contact support.'},
                status=status.HTTP_404_NOT_FOUND
            )
    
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
            'energy_balance': float(prosumer.energy_balance),
            'recent_generated': float(recent_data.aggregate(Sum('energy_generated'))['energy_generated__sum'] or 0),
            'recent_consumed': float(recent_data.aggregate(Sum('energy_consumed'))['energy_consumed__sum'] or 0),
            'active_listings': prosumer.listings.filter(is_active=True).count(),
            'total_transactions': Transaction.objects.filter(
                Q(buyer=prosumer) | Q(seller=prosumer)
            ).count(),
        }
        
        return Response(stats)
    
    @action(detail=True, methods=['get'])
    def forecast(self, request, pk=None):
        """
        Get AI-based energy forecast for a prosumer.
        
        GET /api/energy/prosumers/{id}/forecast/?hours=24
        """
        prosumer = self.get_object()
        forecast_hours = int(request.query_params.get('hours', 24))
        
        # Limit forecast to reasonable range
        forecast_hours = max(1, min(168, forecast_hours))  # 1 hour to 7 days
        
        forecast_service = get_forecast_service()
        forecast_result = forecast_service.forecast_prosumer(
            prosumer_id=prosumer.id,
            forecast_hours=forecast_hours
        )
        
        return Response(forecast_result)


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
    
    @action(detail=False, methods=['get'])
    def current_price(self, request):
        """Get current dynamic price for energy."""
        price = PricingService.calculate_dynamic_price()
        price_history = PricingService.get_price_history(days=7)
        
        return Response({
            'current_price_wei': float(price),
            'current_price_eth': float(price) / 1e18,
            'price_history': price_history,
        })
    
    def get_serializer_class(self):
        if self.action == 'create':
            return EnergyListingCreateSerializer
        return EnergyListingSerializer
    
    def perform_create(self, serializer):
        """
        Create listing with ownership validation and surplus check.
        Uses dynamic pricing if price not provided.
        """
        # Get current user's prosumer
        try:
            prosumer = Prosumer.objects.get(user=self.request.user, is_active=True)
        except Prosumer.DoesNotExist:
            raise serializers.ValidationError(
                {'error': 'No prosumer profile found. Please contact support.'}
            )
        
        # Validate that prosumer in request matches current user
        requested_prosumer_id = self.request.data.get('prosumer')
        if requested_prosumer_id and int(requested_prosumer_id) != prosumer.id:
            raise serializers.ValidationError(
                {'error': 'You can only create listings for your own prosumer profile.'}
            )
        
        # Get latest energy data to check surplus
        latest_data = EnergyData.objects.filter(
            prosumer=prosumer
        ).order_by('-timestamp').first()
        
        # Get total available from existing active listings
        existing_listings_total = EnergyListing.objects.filter(
            prosumer=prosumer,
            is_active=True
        ).aggregate(total=Sum('available_amount'))['total'] or Decimal('0')
        
        # Calculate available surplus
        current_surplus = latest_data.energy_surplus if latest_data else Decimal('0')
        total_available = current_surplus + existing_listings_total
        
        energy_amount = Decimal(str(self.request.data.get('energy_amount', 0)))
        
        # Provide helpful error messages
        if not latest_data:
            raise serializers.ValidationError(
                {
                    'error': 'No energy data available. Please run simulation first to generate energy data.',
                    'current_surplus': 0,
                    'total_available': 0
                }
            )
        
        if total_available <= 0:
            raise serializers.ValidationError(
                {
                    'error': f'No surplus energy available. Current surplus: {current_surplus} kWh. Please run simulation or wait for energy generation.',
                    'current_surplus': float(current_surplus),
                    'total_available': float(total_available)
                }
            )
        
        if energy_amount > total_available:
            raise serializers.ValidationError(
                {
                    'error': f'Insufficient surplus. Available: {total_available} kWh (Current: {current_surplus} kWh + Existing listings: {existing_listings_total} kWh), Requested: {energy_amount} kWh',
                    'current_surplus': float(current_surplus),
                    'total_available': float(total_available),
                    'requested': float(energy_amount)
                }
            )
        
        # If price not provided, use dynamic pricing
        if 'price_per_kwh' not in self.request.data or not self.request.data.get('price_per_kwh'):
            dynamic_price = PricingService.calculate_dynamic_price(prosumer_id=prosumer.id)
            serializer.validated_data['price_per_kwh'] = dynamic_price
        
        # Set prosumer to current user's prosumer
        serializer.save(prosumer=prosumer)
    
    def perform_update(self, serializer):
        """Ensure users can only update their own listings."""
        listing = self.get_object()
        try:
            prosumer = Prosumer.objects.get(user=self.request.user, is_active=True)
        except Prosumer.DoesNotExist:
            raise serializers.ValidationError({'error': 'No prosumer profile found.'})
        
        if listing.prosumer != prosumer:
            raise serializers.ValidationError(
                {'error': 'You can only update your own listings.'}
            )
        
        serializer.save()
    
    def perform_destroy(self, instance):
        """Ensure users can only delete their own listings."""
        try:
            prosumer = Prosumer.objects.get(user=self.request.user, is_active=True)
        except Prosumer.DoesNotExist:
            raise serializers.ValidationError({'error': 'No prosumer profile found.'})
        
        if instance.prosumer != prosumer:
            raise serializers.ValidationError(
                {'error': 'You can only delete your own listings.'}
            )
        
        instance.delete()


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


class EnergyRequestView(APIView):
    """
    API endpoint for requesting energy.
    
    POST /api/energy/request/
    {
        "buyer_id": 1,
        "required_units": 5.5,
        "max_price_per_kwh": 1000000000000000
    }
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """
        Request energy from the marketplace.
        
        Finds eligible sellers and executes trade with best price.
        """
        buyer_id = request.data.get('buyer_id')
        required_units = request.data.get('required_units')
        max_price_per_kwh = request.data.get('max_price_per_kwh')
        
        # Validate inputs
        if not buyer_id:
            return Response(
                {'error': 'buyer_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not required_units or required_units <= 0:
            return Response(
                {'error': 'required_units must be greater than 0'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not max_price_per_kwh or max_price_per_kwh <= 0:
            return Response(
                {'error': 'max_price_per_kwh must be greater than 0'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            required_units = Decimal(str(required_units))
            max_price_per_kwh = Decimal(str(max_price_per_kwh))
        except (ValueError, TypeError):
            return Response(
                {'error': 'Invalid numeric values'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Execute trade
        transaction, error = TradingService.execute_trade(
            buyer_id=buyer_id,
            required_units=required_units,
            max_price_per_kwh=max_price_per_kwh
        )
        
        if error:
            return Response(
                {'error': error},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Serialize and return transaction
        serializer = TransactionSerializer(transaction)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    def get(self, request):
        """
        Get eligible sellers for energy request.
        
        GET /api/energy/request/?required_units=5.5&max_price_per_kwh=1000000000000000
        """
        required_units = request.query_params.get('required_units')
        max_price_per_kwh = request.query_params.get('max_price_per_kwh')
        exclude_prosumer_id = request.query_params.get('exclude_prosumer_id')
        
        if not required_units or not max_price_per_kwh:
            return Response(
                {'error': 'required_units and max_price_per_kwh are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            required_units = Decimal(str(required_units))
            max_price_per_kwh = Decimal(str(max_price_per_kwh))
            exclude_id = int(exclude_prosumer_id) if exclude_prosumer_id else None
        except (ValueError, TypeError):
            return Response(
                {'error': 'Invalid numeric values'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        eligible_sellers = TradingService.find_eligible_sellers(
            required_units=required_units,
            max_price_per_kwh=max_price_per_kwh,
            exclude_prosumer_id=exclude_id
        )
        
        return Response({
            'eligible_sellers': eligible_sellers,
            'count': len(eligible_sellers)
        })

