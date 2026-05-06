"""
API views for energy trading.
"""
from rest_framework import viewsets, status, serializers
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.views import APIView
from django.db.models import Sum, Q, Count, F
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from .models import (
    Prosumer, EnergyData, EnergyListing, Transaction, Wallet, 
    WalletTransaction, ProsumerSimulation, EnergySimulationData
)
from .serializers import (
    ProsumerSerializer, EnergyDataSerializer, EnergyDataCreateSerializer,
    EnergyListingSerializer, EnergyListingCreateSerializer, TransactionSerializer,
    WalletSerializer, WalletTransactionSerializer, WalletTopupSerializer,
    ProsumerSimulationSerializer,
)
from backend.apps.blockchain.services.web3_service import get_web3_service
from backend.apps.blockchain.services.event_listener import BlockchainEventListener
from backend.services.trading_service import TradingService
from backend.services.pricing_service import PricingService
from backend.services.forecast_service import get_forecast_service


class ProsumerViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing prosumers. Returns only the current user's prosumer (user-specific data isolation).
    """
    serializer_class = ProsumerSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return only the logged-in user's prosumer(s)."""
        return Prosumer.objects.filter(
            user=self.request.user,
            is_active=True
        ).select_related('user')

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
        
        now = timezone.now()
        # Current period (last 30 days) and previous period (30-60 days ago)
        thirty_days_ago = now - timedelta(days=30)
        sixty_days_ago = now - timedelta(days=60)

        # --- Energy data for current & previous periods ---
        current_energy = EnergyData.objects.filter(
            prosumer=prosumer,
            timestamp__gte=thirty_days_ago
        )
        previous_energy = EnergyData.objects.filter(
            prosumer=prosumer,
            timestamp__gte=sixty_days_ago,
            timestamp__lt=thirty_days_ago
        )

        current_gen = float(current_energy.aggregate(s=Sum('energy_generated'))['s'] or 0)
        current_con = float(current_energy.aggregate(s=Sum('energy_consumed'))['s'] or 0)
        prev_gen = float(previous_energy.aggregate(s=Sum('energy_generated'))['s'] or 0)
        prev_con = float(previous_energy.aggregate(s=Sum('energy_consumed'))['s'] or 0)

        # --- Transactions for current & previous periods ---
        all_tx = Transaction.objects.filter(
            Q(buyer=prosumer) | Q(seller=prosumer)
        )
        current_tx = all_tx.filter(timestamp__gte=thirty_days_ago)
        previous_tx = all_tx.filter(timestamp__gte=sixty_days_ago, timestamp__lt=thirty_days_ago)

        # --- CO₂ Saved Calculation ---
        # Correct method: CO₂ saved = renewable energy generated × grid emission factor
        # Every kWh of solar/renewable energy displaces fossil fuel grid electricity
        # whether self-consumed or traded, so ALL generation counts.
        # Source: CEA India grid emission factor = 0.716 kg CO₂/kWh (2022-23)
        from django.conf import settings
        co2_per_kwh = settings.WALLET_CONFIG.get('CO2_SAVINGS_PER_KWH', 0.716)
        tokens_per_kwh = settings.WALLET_CONFIG.get('TOKENS_PER_KWH', 10.0)

        total_co2 = float(prosumer.total_energy_generated) * co2_per_kwh
        current_co2 = current_gen * co2_per_kwh
        prev_co2 = prev_gen * co2_per_kwh

        # Actual earnings: tokens received from sales (seller side)
        sales_tx = Transaction.objects.filter(seller=prosumer)
        current_sales = sales_tx.filter(timestamp__gte=thirty_days_ago)
        previous_sales = sales_tx.filter(timestamp__gte=sixty_days_ago, timestamp__lt=thirty_days_ago)

        current_earnings = float(current_sales.aggregate(s=Sum('tokens_spent'))['s'] or 0)
        prev_earnings = float(previous_sales.aggregate(s=Sum('tokens_spent'))['s'] or 0)
        total_earnings = float(sales_tx.aggregate(s=Sum('tokens_spent'))['s'] or 0)

        # ETH/Wei earnings (seller side)
        current_earnings_wei = float(current_sales.aggregate(s=Sum('total_price'))['s'] or 0)
        prev_earnings_wei = float(previous_sales.aggregate(s=Sum('total_price'))['s'] or 0)
        total_earnings_wei = float(sales_tx.aggregate(s=Sum('total_price'))['s'] or 0)

        # INR earnings (based on tokens * INR_PER_TOKEN)
        inr_per_token = settings.WALLET_CONFIG.get('INR_PER_TOKEN', 1.0)
        current_earnings_inr = current_earnings * inr_per_token
        prev_earnings_inr = prev_earnings * inr_per_token
        total_earnings_inr = total_earnings * inr_per_token

        # Totals from all transactions
        total_sold_all = float(sales_tx.aggregate(s=Sum('energy_amount'))['s'] or 0)
        total_bought_all = float(Transaction.objects.filter(buyer=prosumer).aggregate(s=Sum('energy_amount'))['s'] or 0)

        # Current period energy sold/bought from transactions
        current_sold_kwh = float(current_sales.aggregate(s=Sum('energy_amount'))['s'] or 0)
        current_bought_kwh = float(
            Transaction.objects.filter(buyer=prosumer, timestamp__gte=thirty_days_ago)
            .aggregate(s=Sum('energy_amount'))['s'] or 0
        )
        
        # --- Excess Distribution (last 30 days) ---
        sim_data = EnergySimulationData.objects.filter(
            prosumer=prosumer,
            timestamp__gte=thirty_days_ago
        )
        
        current_exported_grid = float(sim_data.aggregate(s=Sum('exported_to_grid'))['s'] or 0)
        current_imported_grid = float(sim_data.aggregate(s=Sum('imported_from_grid'))['s'] or 0)
        current_battery_stored = float(sim_data.aggregate(s=Sum('battery_charged'))['s'] or 0)
        current_battery_used = float(sim_data.aggregate(s=Sum('battery_discharged'))['s'] or 0)

        # --- Percentage changes (current vs previous 30-day period) ---
        def pct_change(current, previous):
            if previous == 0:
                return 100.0 if current > 0 else 0.0
            return round(((current - previous) / previous) * 100, 1)

        gen_change = pct_change(current_gen, prev_gen)
        con_change = pct_change(current_con, prev_con)
        co2_change = pct_change(current_co2, prev_co2)  # Tracks generation change since CO₂ ∝ generation
        earnings_change = pct_change(current_earnings, prev_earnings)
        earnings_change_wei = pct_change(current_earnings_wei, prev_earnings_wei)

        # Recent transactions summary (last 5 for tooltip)
        recent_tx_list = all_tx.order_by('-timestamp')[:5]
        recent_tx_details = []
        for tx in recent_tx_list:
            is_sale = (tx.seller_id == prosumer.id)
            recent_tx_details.append({
                'type': 'Sell' if is_sale else 'Buy',
                'energy_kwh': float(tx.energy_amount),
                'co2_saved_kg': float(tx.energy_amount) * co2_per_kwh,
                'tokens': float(tx.tokens_spent),
                'counterparty': tx.buyer.user.username if is_sale else tx.seller.user.username,
                'timestamp': tx.timestamp.isoformat(),
            })

        stats = {
            'prosumer_id': prosumer.id,
            # Totals aggregated from all records
            'total_energy_generated': float(prosumer.total_energy_generated),
            'total_energy_consumed': float(prosumer.total_energy_consumed),
            'total_energy_sold': total_sold_all,
            'total_energy_bought': total_bought_all,
            'energy_balance': float(prosumer.energy_balance),
            # Period data
            'recent_generated': current_gen,
            'recent_consumed': current_con,
            'prev_generated': prev_gen,
            'prev_consumed': prev_con,
            # CO₂ savings (based on total renewable generation × emission factor)
            'total_co2_saved': round(total_co2, 3),
            'current_co2_saved': round(current_co2, 3),
            'prev_co2_saved': round(prev_co2, 3),
            'total_earnings_tokens': total_earnings,
            'current_earnings_tokens': current_earnings,
            'prev_earnings_tokens': prev_earnings,
            'total_earnings_wei': total_earnings_wei,
            'current_earnings_wei': current_earnings_wei,
            'prev_earnings_wei': prev_earnings_wei,
            'total_earnings_inr': total_earnings_inr,
            'current_earnings_inr': current_earnings_inr,
            'prev_earnings_inr': prev_earnings_inr,
            # Period energy traded
            'current_sold_kwh': current_sold_kwh,
            'current_bought_kwh': current_bought_kwh,
            # Excess Distribution (30d)
            'current_exported_grid': current_exported_grid,
            'current_imported_grid': current_imported_grid,
            'current_battery_stored': current_battery_stored,
            'current_battery_used': current_battery_used,
            # Percentage changes (30-day vs previous 30-day)
            'gen_change_pct': gen_change,
            'con_change_pct': con_change,
            'co2_change_pct': co2_change,
            'earnings_change_pct': earnings_change,
            'earnings_change_wei_pct': earnings_change_wei,
            # Config constants used in calculations
            'co2_per_kwh': co2_per_kwh,
            'tokens_per_kwh': tokens_per_kwh,
            'inr_per_token': inr_per_token,
            # Counts
            'active_listings': prosumer.listings.filter(is_active=True).count(),
            'total_transactions': all_tx.count(),
            'current_period_transactions': current_tx.count(),
            # Recent transactions for tooltip breakdown
            'recent_transactions': recent_tx_details,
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

        # User-specific data isolation: only show current user's prosumer data
        try:
            prosumer = Prosumer.objects.get(user=self.request.user, is_active=True)
            queryset = queryset.filter(prosumer=prosumer)
        except Prosumer.DoesNotExist:
            return queryset.none()

        # Filter by prosumer_id if provided (must match own prosumer)
        prosumer_id = self.request.query_params.get('prosumer_id', None)
        if prosumer_id and str(prosumer_id) != str(prosumer.id):
            return queryset.none()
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

    def perform_create(self, serializer):
        """Ensure energy data is created only for the current user's prosumer."""
        try:
            prosumer = Prosumer.objects.get(user=self.request.user, is_active=True)
        except Prosumer.DoesNotExist:
            raise serializers.ValidationError({'error': 'No prosumer profile found.'})
        serializer.save(prosumer=prosumer)
    
    @action(detail=False, methods=['post'])
    def bulk_create(self, request):
        """Create multiple energy data entries for current user's prosumer only."""
        try:
            prosumer = Prosumer.objects.get(user=request.user, is_active=True)
        except Prosumer.DoesNotExist:
            return Response(
                {'error': 'No prosumer profile found.'},
                status=status.HTTP_403_FORBIDDEN
            )
        serializer = EnergyDataCreateSerializer(data=request.data, many=True)
        serializer.is_valid(raise_exception=True)
        to_create = []
        for item in serializer.validated_data:
            gen = item.get('energy_generated', 0)
            cons = item.get('energy_consumed', 0)
            to_create.append(EnergyData(
                prosumer=prosumer,
                timestamp=item['timestamp'],
                energy_generated=gen,
                energy_consumed=cons,
                energy_surplus=gen - cons,
            ))
        EnergyData.objects.bulk_create(to_create)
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


class EnergySimulationDataViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for enriched energy simulation data.
    """
    from .models import EnergySimulationData
    from .serializers import EnergySimulationDataSerializer
    serializer_class = EnergySimulationDataSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None
    
    def get_queryset(self):
        from .models import EnergySimulationData
        queryset = EnergySimulationData.objects.select_related('prosumer__user').all()

        # User-specific data isolation: only show current user's prosumer data
        try:
            prosumer = Prosumer.objects.get(user=self.request.user, is_active=True)
            queryset = queryset.filter(prosumer=prosumer)
        except Prosumer.DoesNotExist:
            return queryset.none()

        # Filter by prosumer_id if provided (must match own prosumer)
        prosumer_id = self.request.query_params.get('prosumer_id', None)
        if prosumer_id and str(prosumer_id) != str(prosumer.id):
            return queryset.none()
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
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get summary statistics for energy simulation data."""
        queryset = self.get_queryset()
        
        # Aggregate statistics
        summary = queryset.aggregate(
            total_generated=Sum('energy_generated'),
            total_consumed=Sum('energy_consumed'),
            total_surplus=Sum('energy_surplus'),
            total_exported=Sum('exported_to_grid'),
            total_imported=Sum('imported_from_grid'),
            count=Count('id')
        )
        
        return Response({
            'total_generated': float(summary['total_generated'] or 0),
            'total_consumed': float(summary['total_consumed'] or 0),
            'total_surplus': float(summary['total_surplus'] or 0),
            'total_exported': float(summary['total_exported'] or 0),
            'total_imported': float(summary['total_imported'] or 0),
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

    def create(self, request, *args, **kwargs):
        """
        Create a new listing by executing an on-chain transaction.

        Flow:
        - Validate request and surplus using existing logic.
        - Call Web3Service.create_energy_listing() to write to the blockchain.
        - After confirmation, sync listing from blockchain into Django via event listener.
        - Return the synced listing plus blockchain metadata (tx hash, block, gas, polygonscan URL).
        """
        # Get current user's prosumer
        try:
            prosumer = Prosumer.objects.get(user=request.user, is_active=True)
        except Prosumer.DoesNotExist:
            raise serializers.ValidationError(
                {'error': 'No prosumer profile found. Please contact support.'}
            )

        # Validate that prosumer in request matches current user (if provided)
        requested_prosumer_id = request.data.get('prosumer')
        if requested_prosumer_id and int(requested_prosumer_id) != prosumer.id:
            raise serializers.ValidationError(
                {'error': 'You can only create listings for your own prosumer profile.'}
            )

        if not prosumer.wallet_address:
            raise serializers.ValidationError(
                {'error': 'Prosumer does not have an associated blockchain wallet address.'}
            )

        # Base serializer validation (energy_amount, price, expires_at)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        validated = serializer.validated_data
        energy_amount = validated['energy_amount']  # Decimal kWh
        price_per_kwh = validated.get('price_per_kwh')
        expires_at = validated.get('expires_at')

        # Prefer live simulation surplus (matches House card) when available; else use persisted EnergyData
        current_surplus = None
        has_live_surplus = False
        try:
            from backend.services.live_simulation import get_current_state
            houses = get_current_state(request.user)
            live_house = next((h for h in (houses or []) if h.get('house_id') == prosumer.id), None)
            if live_house is not None and live_house.get('energy_surplus') is not None:
                current_surplus = Decimal(str(live_house['energy_surplus']))
                has_live_surplus = True
        except Exception:
            pass
        if current_surplus is None:
            latest_data = EnergyData.objects.filter(
                prosumer=prosumer
            ).order_by('-timestamp').first()
            current_surplus = latest_data.energy_surplus if latest_data else Decimal('0')

        # Get total available from existing active listings
        existing_listings_total = EnergyListing.objects.filter(
            prosumer=prosumer,
            is_active=True
        ).aggregate(total=Sum('available_amount'))['total'] or Decimal('0')

        total_available = current_surplus + existing_listings_total

        # Require some surplus source (live simulation or persisted EnergyData)
        if not has_live_surplus:
            latest_data = EnergyData.objects.filter(prosumer=prosumer).order_by('-timestamp').first()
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
                    'error': (
                        'No surplus energy available. '
                        f'Current surplus: {current_surplus} kWh. '
                        'Please run simulation or wait for energy generation.'
                    ),
                    'current_surplus': float(current_surplus),
                    'total_available': float(total_available)
                }
            )

        if energy_amount > total_available:
            raise serializers.ValidationError(
                {
                    'error': (
                        f'Insufficient surplus. Available: {total_available} kWh '
                        f'(Current: {current_surplus} kWh + '
                        f'Existing listings: {existing_listings_total} kWh), '
                        f'Requested: {energy_amount} kWh'
                    ),
                    'current_surplus': float(current_surplus),
                    'total_available': float(total_available),
                    'requested': float(energy_amount)
                }
            )

        # If price not provided, use dynamic pricing
        if price_per_kwh is None:
            dynamic_price = PricingService.calculate_dynamic_price(prosumer_id=prosumer.id)
            price_per_kwh = dynamic_price

        # Convert to on-chain units
        from decimal import Decimal as _D

        energy_amount_wei = int(_D(str(energy_amount)) * _D("1e18"))

        # Map expires_at to expires_in_hours for contract
        if expires_at:
            now = timezone.now()
            delta_seconds = max(0, int((expires_at - now).total_seconds()))
            expires_in_hours = delta_seconds // 3600
        else:
            expires_in_hours = 0

        try:
            web3_service = get_web3_service()
        except ConnectionError as e:
            return Response(
                {
                    'error': (
                        'Blockchain provider is unreachable. Set WEB3_PROVIDER_URL to a working '
                        'Polygon RPC (e.g. from Alchemy, Infura, or use Amoy testnet). '
                        'Details: ' + str(e)
                    ),
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        onchain_result = web3_service.create_energy_listing(
            wallet_address=prosumer.wallet_address,
            energy_amount=energy_amount_wei,
            price_per_kwh=int(price_per_kwh),
            expires_in_hours=int(expires_in_hours),
        )

        if not onchain_result.get('success'):
            return Response(
                {
                    'error': onchain_result.get('error', 'Failed to create listing on-chain'),
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        event_data = onchain_result.get('event_data') or {}
        listing_id = event_data.get('listingId')
        if listing_id is None:
            return Response(
                {
                    'error': 'On-chain listing creation succeeded but no listingId was returned in event data.',
                    'tx_hash': onchain_result.get('tx_hash'),
                    'polygonscan_url': onchain_result.get('polygonscan_url'),
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        # Sync listing from blockchain into Django (source of truth)
        listener = BlockchainEventListener()
        listing = listener.sync_listing_from_blockchain(int(listing_id))

        if listing is None:
            return Response(
                {
                    'error': 'Failed to sync listing from blockchain after on-chain creation.',
                    'tx_hash': onchain_result.get('tx_hash'),
                    'polygonscan_url': onchain_result.get('polygonscan_url'),
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        # Attach tx hash to listing for reference
        listing.blockchain_tx_hash = onchain_result.get('tx_hash')
        listing.save(update_fields=['blockchain_tx_hash'])

        output_serializer = EnergyListingSerializer(listing)
        return Response(
            {
                'listing': output_serializer.data,
                'tx_hash': onchain_result.get('tx_hash'),
                'block_number': onchain_result.get('block_number'),
                'gas_used': onchain_result.get('gas_used'),
                'polygonscan_url': onchain_result.get('polygonscan_url'),
                'event_data': event_data,
            },
            status=status.HTTP_201_CREATED
        )
    
    def perform_create(self, serializer):
        """
        Disable direct ORM-based listing creation.

        Active listings must be created on-chain via the smart contract and
        synced into the database by the blockchain event listener.
        """
        raise serializers.ValidationError(
            {
                'error': (
                    'Direct listing creation is disabled. '
                    'Create listings via the blockchain (smart contract) so that '
                    'they can be synced into the system from on-chain events.'
                )
            }
        )
    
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
        
        # Execute trade (on-chain)
        result, error = TradingService.execute_trade(
            buyer_id=buyer_id,
            required_units=required_units,
            max_price_per_kwh=max_price_per_kwh
        )
        
        if error:
            return Response(
                {'error': error},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        transaction = result.get('transaction')
        tx_hash = result.get('tx_hash')
        block_number = result.get('block_number')
        gas_used = result.get('gas_used')
        polygonscan_url = result.get('polygonscan_url')
        event_data = result.get('event_data')

        # Serialize and return transaction plus blockchain metadata
        tx_payload = TransactionSerializer(transaction).data if transaction else None

        return Response(
            {
                'transaction': tx_payload,
                'tx_hash': tx_hash,
                'block_number': block_number,
                'gas_used': gas_used,
                'polygonscan_url': polygonscan_url,
                'event_data': event_data,
            },
            status=status.HTTP_201_CREATED
        )
    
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


class TradeInvoiceView(APIView):
    """
    API endpoint for trade invoice.
    
    GET /api/energy/trades/{trade_id}/invoice/
    Returns detailed invoice information for a specific trade.
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, trade_id):
        """Get trade invoice by trade_id."""
        try:
            # Find transaction by trade_id
            transaction = Transaction.objects.select_related(
                'listing', 'buyer__user', 'seller__user'
            ).get(trade_id=trade_id)
        except Transaction.DoesNotExist:
            return Response(
                {'error': f'Trade with ID {trade_id} not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Build invoice data
        from django.conf import settings
        
        invoice_data = {
            'trade_id': transaction.trade_id,
            'invoice_date': transaction.timestamp.isoformat(),
            'buyer': {
                'id': transaction.buyer.id,
                'username': transaction.buyer.user.username,
                'house_address': transaction.buyer.house_address,
            },
            'seller': {
                'id': transaction.seller.id,
                'username': transaction.seller.user.username,
                'house_address': transaction.seller.house_address,
            },
            'energy_details': {
                'amount_kwh': float(transaction.energy_amount),
                'price_per_kwh_wei': float(transaction.price_per_kwh),
                'total_price_wei': float(transaction.total_price),
            },
            'payment_details': {
                'tokens_spent': transaction.tokens_spent,
                'tokens_per_kwh_base': settings.WALLET_CONFIG.get('TOKENS_PER_KWH', 10.0),
                'pricing_model': 'DOMESTIC_SLABS',
                'slab_breakdown': {
                    '0-50_units': '₹3.35',
                    '51-100_units': '₹4.25',
                    '101-150_units': '₹5.35',
                    'Above_150_units': '₹7.20',
                }
            },
            'environmental_impact': {
                'co2_saved_kg': transaction.co2_saved,
                'co2_per_kwh': settings.WALLET_CONFIG.get('CO2_SAVINGS_PER_KWH', 0.5),
                'description': 'CO₂ emissions saved by trading renewable energy',
            },
            'blockchain': {
                'transaction_hash': transaction.blockchain_tx_hash,
                'blockchain_transaction_id': transaction.blockchain_transaction_id,
            },
        }
        
        return Response(invoice_data)


class SimulationCurrentStateView(APIView):
    """
    Live simulation state for dashboard. In-memory only; no historical DB change.

    GET /api/simulation/current-state/
    Returns all houses the user can see with live metrics (energy_generated, energy_consumed,
    energy_surplus, battery_level, exported_to_grid, imported_from_grid, etc.).
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from backend.services.live_simulation import get_current_state
        houses = get_current_state(request.user)
        return Response({'houses': houses})


class SimulationUpdateHouseView(APIView):
    """
    Update editable simulation parameters for one house and recalc current timestep.

    POST /api/simulation/update-house/
    Body: { "house_id": int, "solar_capacity_kw": float?, "base_load_kw": float?, "battery_capacity_kwh": float? }
    Returns updated house metrics for that house. Overrides apply only to future steps; no historical DB change.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        from backend.services.live_simulation import update_house
        house_id = request.data.get('house_id')
        if house_id is None:
            return Response(
                {'error': 'house_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        try:
            house_id = int(house_id)
        except (TypeError, ValueError):
            return Response(
                {'error': 'house_id must be an integer'},
                status=status.HTTP_400_BAD_REQUEST
            )
        result = update_house(
            request.user,
            house_id,
            solar_capacity_kw=request.data.get('solar_capacity_kw'),
            base_load_kw=request.data.get('base_load_kw'),
            battery_capacity_kwh=request.data.get('battery_capacity_kwh'),
        )
        if result is None:
            return Response(
                {'error': 'House not found or you are not allowed to edit it.'},
                status=status.HTTP_404_NOT_FOUND
            )
        return Response(result)


class WalletView(APIView):
    """
    API endpoint for wallet operations.

    GET /api/wallet/ - Get current user's wallet
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get current user's wallet, synced with blockchain balance."""
        wallet, created = Wallet.objects.get_or_create(user=request.user, defaults={'token_balance': 0.0})
        
        try:
            prosumer = Prosumer.objects.get(user=request.user, is_active=True)
            if prosumer.wallet_address:
                # token_balance is managed off-chain via trades (sync_transaction_from_blockchain) and top-ups.
                pass
        except Prosumer.DoesNotExist:
            pass
            
        serializer = WalletSerializer(wallet)
        status_code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
        return Response(serializer.data, status=status_code)


class WalletTransactionListView(APIView):
    """
    API endpoint for wallet transaction history.
    
    GET /api/wallet/transactions/ - Get wallet transaction history for current user
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get wallet transaction history."""
        try:
            wallet = Wallet.objects.get(user=request.user)
            transactions = WalletTransaction.objects.filter(wallet=wallet).select_related(
                'linked_trade', 'linked_trade__buyer__user', 'linked_trade__seller__user'
            ).order_by('-timestamp')
            
            serializer = WalletTransactionSerializer(transactions, many=True)
            return Response({
                'results': serializer.data,
                'count': len(serializer.data)
            })
        except Wallet.DoesNotExist:
            return Response(
                {'error': 'Wallet not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class WalletTopupView(APIView):
    """
    API endpoint for wallet top-up (simulated).
    
    POST /api/wallet/topup/
    {
        "amount": 100.0,
        "payment_method": "SIMULATED"
    }
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Simulate wallet top-up (for testing/demo purposes)."""
        serializer = WalletTopupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        amount = serializer.validated_data['amount']
        payment_method = serializer.validated_data.get('payment_method', 'SIMULATED')
        
        try:
            wallet = Wallet.objects.get(user=request.user)
        except Wallet.DoesNotExist:
            wallet = Wallet.objects.create(user=request.user, token_balance=0.0)
        
        # Simulate top-up (atomic operation)
        from django.db import transaction as db_transaction
        with db_transaction.atomic():
            wallet.refresh_from_db()
            wallet.token_balance += amount
            wallet.save(update_fields=['token_balance'])
            
            # Create wallet transaction record
            wallet_transaction = WalletTransaction.objects.create(
                wallet=wallet,
                amount=amount,
                transaction_type='TOPUP',
                reference_id=f"TOPUP-{timezone.now().strftime('%Y%m%d%H%M%S')}-{wallet.user.id}"
            )
        
        wallet_serializer = WalletSerializer(wallet)
        transaction_serializer = WalletTransactionSerializer(wallet_transaction)
        
        return Response({
            'wallet': wallet_serializer.data,
            'transaction': transaction_serializer.data,
            'message': f'Successfully topped up {amount} tokens via {payment_method} (simulated)'
        }, status=status.HTTP_201_CREATED)


class AllDataView(APIView):
    """
    Fetch all data from the database (admin only).
    
    GET /api/energy/all-data/
    
    Returns prosumers, energy_data, listings, transactions, wallets,
    wallet_transactions, prosumer_simulations, and users (id, username, email only).
    """
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        from django.contrib.auth.models import User
        from .serializers import ProsumerSerializer, EnergyDataSerializer, EnergyListingSerializer
        from .serializers import TransactionSerializer, WalletSerializer, WalletTransactionSerializer
        from .serializers import ProsumerSimulationSerializer, UserSerializer

        prosumers = Prosumer.objects.select_related('user').all()
        energy_data = EnergyData.objects.select_related('prosumer__user').all()
        listings = EnergyListing.objects.select_related('prosumer__user').all()
        transactions = Transaction.objects.select_related(
            'listing', 'buyer__user', 'seller__user'
        ).all()
        wallets = Wallet.objects.select_related('user').all()
        wallet_transactions = WalletTransaction.objects.select_related(
            'wallet__user', 'linked_trade'
        ).all()
        simulations = ProsumerSimulation.objects.select_related('prosumer__user').all()
        users = User.objects.all()

        return Response({
            'users': UserSerializer(users, many=True).data,
            'prosumers': ProsumerSerializer(prosumers, many=True).data,
            'energy_data': EnergyDataSerializer(energy_data, many=True).data,
            'listings': EnergyListingSerializer(listings, many=True).data,
            'transactions': TransactionSerializer(transactions, many=True).data,
            'wallets': WalletSerializer(wallets, many=True).data,
            'wallet_transactions': WalletTransactionSerializer(wallet_transactions, many=True).data,
            'prosumer_simulations': ProsumerSimulationSerializer(simulations, many=True).data,
            'counts': {
                'users': users.count(),
                'prosumers': prosumers.count(),
                'energy_data': energy_data.count(),
                'listings': listings.count(),
                'transactions': transactions.count(),
                'wallets': wallets.count(),
                'wallet_transactions': wallet_transactions.count(),
                'prosumer_simulations': simulations.count(),
            },
        })

