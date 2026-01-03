# Wattrix Integration Code Examples

Code snippets demonstrating how to integrate all Wattrix modules.

## 1. Simulation → Backend Integration

### Ingestion Script

```python
# backend/management/commands/ingest_simulation_data.py
from django.core.management.base import BaseCommand
from backend.services.simulation_ingestion import ingest_simulation_data

# Usage:
# python manage.py ingest_simulation_data simulation/outputs/results/simulation_output.json --create-prosumers
```

### API Endpoint for Ingestion

```python
# backend/apps/energy_trading/views.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from backend.services.simulation_ingestion import ingest_simulation_data

@api_view(['POST'])
@permission_classes([IsAdminUser])
def ingest_simulation_data_api(request):
    """API endpoint to ingest simulation data."""
    json_file = request.FILES.get('file')
    if not json_file:
        return Response({'error': 'No file provided'}, status=400)
    
    # Save uploaded file temporarily
    import tempfile
    with tempfile.NamedTemporaryFile(delete=False, suffix='.json') as tmp:
        for chunk in json_file.chunks():
            tmp.write(chunk)
        tmp_path = tmp.name
    
    try:
        stats = ingest_simulation_data(tmp_path, create_prosumers=True)
        return Response(stats)
    finally:
        os.unlink(tmp_path)
```

## 2. AI Forecasting → Backend Integration

### Forecast API Endpoint

```python
# backend/apps/analytics/views.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from backend.services.forecast_service import ForecastService

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_forecast(request, prosumer_id):
    """Get energy forecast for a prosumer."""
    forecast_service = ForecastService(model_dir='ai/models/lstm_model')
    
    try:
        forecast = forecast_service.generate_forecast(prosumer_id, forecast_hours=24)
        return Response(forecast)
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_trading_recommendations(request, prosumer_id):
    """Get trading recommendations based on forecast."""
    forecast_service = ForecastService(model_dir='ai/models/lstm_model')
    
    try:
        recommendations = forecast_service.generate_trading_recommendations(prosumer_id)
        return Response(recommendations)
    except Exception as e:
        return Response({'error': str(e)}, status=500)
```

### Using Forecasts in Listing Creation

```python
# backend/apps/energy_trading/views.py (extended)
from backend.services.forecast_service import ForecastService

class EnergyListingViewSet(viewsets.ModelViewSet):
    def create(self, request, *args, **kwargs):
        # Get forecast-based recommendations
        forecast_service = ForecastService()
        recommendations = forecast_service.generate_trading_recommendations(
            request.data.get('prosumer')
        )
        
        # Include recommendations in response (user can use them)
        response = super().create(request, *args, **kwargs)
        response.data['recommendations'] = recommendations
        
        return response
```

## 3. Backend → Blockchain Integration

### Creating Listing on Blockchain

```python
# backend/apps/energy_trading/views.py
from backend.apps.blockchain.services.web3_service import get_web3_service

class EnergyListingViewSet(viewsets.ModelViewSet):
    def perform_create(self, serializer):
        listing = serializer.save()
        
        # Sync to blockchain
        try:
            web3_service = get_web3_service()
            prosumer = listing.prosumer
            
            if prosumer.wallet_address:
                # Convert to wei
                energy_wei = int(listing.energy_amount * 1e18)
                price_wei = int(listing.price_per_kwh)
                
                # Create listing on blockchain
                result = web3_service.contract.functions.createEnergyListing(
                    energy_wei,
                    price_wei,
                    0  # No expiration
                ).transact({'from': prosumer.wallet_address})
                
                # Wait for transaction receipt
                receipt = web3_service.w3.eth.wait_for_transaction_receipt(result)
                
                # Get listing ID from event
                event_logs = web3_service.contract.events.EnergyListingCreated().process_receipt(receipt)
                if event_logs:
                    blockchain_listing_id = event_logs[0]['args']['listingId']
                    listing.blockchain_listing_id = blockchain_listing_id
                    listing.blockchain_tx_hash = receipt['transactionHash'].hex()
                    listing.save()
                    
        except Exception as e:
            logger.error(f"Failed to sync listing to blockchain: {e}")
            # Listing still created in database, but not on blockchain
```

### Syncing Blockchain Events

```python
# Periodic task (Celery or cron)
from backend.apps.blockchain.services.event_listener import sync_blockchain_events

# Celery task
@shared_task
def sync_blockchain_events_task():
    """Periodic task to sync blockchain events."""
    sync_blockchain_events()

# Schedule in celerybeat
# CELERY_BEAT_SCHEDULE = {
#     'sync-blockchain-events': {
#         'task': 'backend.apps.blockchain.tasks.sync_blockchain_events_task',
#         'schedule': crontab(minute='*/5'),  # Every 5 minutes
#     },
# }
```

## 4. Frontend Integration

### Fetching Forecasts

```javascript
// frontend/src/services/api.js
export const forecastAPI = {
  getForecast: async (prosumerId) => {
    const response = await api.get(`/analytics/forecasts/${prosumerId}/`)
    return response.data
  },
  
  getRecommendations: async (prosumerId) => {
    const response = await api.get(`/analytics/recommendations/${prosumerId}/`)
    return response.data
  },
}
```

### Displaying Forecasts in Dashboard

```javascript
// frontend/src/components/dashboard/ForecastPanel.jsx
import { useQuery } from 'react-query'
import { forecastAPI } from '../../services/api'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend } from 'recharts'

function ForecastPanel({ prosumerId }) {
  const { data: forecast, isLoading } = useQuery(
    ['forecast', prosumerId],
    () => forecastAPI.getForecast(prosumerId),
    {
      enabled: !!prosumerId,
      refetchInterval: 300000, // 5 minutes
    }
  )
  
  const { data: recommendations } = useQuery(
    ['recommendations', prosumerId],
    () => forecastAPI.getRecommendations(prosumerId),
    {
      enabled: !!prosumerId,
    }
  )
  
  if (isLoading) return <div>Loading forecast...</div>
  
  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-bold mb-4">24-Hour Forecast</h2>
      
      {/* Forecast Chart */}
      <LineChart data={forecast?.data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="hour" />
        <YAxis />
        <Tooltip />
        <Legend />
        <Line type="monotone" dataKey="generation" stroke="#10b981" />
        <Line type="monotone" dataKey="consumption" stroke="#f59e0b" />
      </LineChart>
      
      {/* Recommendations */}
      {recommendations && (
        <div className="mt-4 p-4 bg-blue-50 rounded">
          <h3 className="font-semibold">Trading Recommendation</h3>
          <p>Action: {recommendations.recommended_action}</p>
          {recommendations.recommended_listing_amount > 0 && (
            <p>Suggested amount: {recommendations.recommended_listing_amount} kWh</p>
          )}
        </div>
      )}
    </div>
  )
}
```

### Real-time Updates with React Query

```javascript
// frontend/src/pages/Dashboard.jsx
import { useQuery } from 'react-query'
import { listingsAPI } from '../services/api'

function Dashboard() {
  // Automatic refetching every 15 seconds
  const { data: listings } = useQuery(
    'listings',
    () => listingsAPI.getAll({ active_only: 'true' }),
    {
      refetchInterval: 15000, // 15 seconds
      staleTime: 10000, // Consider data stale after 10 seconds
    }
  )
  
  // ... rest of component
}
```

## 5. Complete Integration Flow Example

### End-to-End: Creating a Listing with Forecast

```python
# Backend: views.py
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_listing_with_forecast(request):
    """Create listing using forecast recommendations."""
    prosumer_id = request.data.get('prosumer_id')
    
    # 1. Get forecast
    forecast_service = ForecastService()
    forecast = forecast_service.generate_forecast(prosumer_id, 24)
    
    # 2. Get recommendations
    recommendations = forecast_service.generate_trading_recommendations(
        prosumer_id, forecast=forecast
    )
    
    # 3. Create listing (user confirms or auto-create)
    if recommendations['recommended_action'] == 'create_listing':
        listing_data = {
            'prosumer': prosumer_id,
            'energy_amount': recommendations['recommended_listing_amount'],
            'price_per_kwh': recommendations['recommended_price_per_kwh'],
        }
        
        # Create in database
        serializer = EnergyListingSerializer(data=listing_data)
        if serializer.is_valid():
            listing = serializer.save()
            
            # 4. Sync to blockchain
            sync_listing_to_blockchain(listing)
            
            return Response({
                'listing': serializer.data,
                'forecast': forecast,
                'recommendations': recommendations
            })
    
    return Response({
        'forecast': forecast,
        'recommendations': recommendations
    })
```

### Frontend: Using Forecast to Create Listing

```javascript
// frontend/src/components/dashboard/CreateListingModal.jsx
import { useMutation, useQuery } from 'react-query'
import { forecastAPI, listingsAPI } from '../../services/api'

function CreateListingModal({ prosumerId, onClose }) {
  // Get forecast and recommendations
  const { data: forecast } = useQuery(
    ['forecast', prosumerId],
    () => forecastAPI.getForecast(prosumerId)
  )
  
  const { data: recommendations } = useQuery(
    ['recommendations', prosumerId],
    () => forecastAPI.getRecommendations(prosumerId)
  )
  
  const createListing = useMutation(
    (data) => listingsAPI.create(data),
    {
      onSuccess: () => {
        // Refetch listings
        queryClient.invalidateQueries('listings')
        onClose()
      },
    }
  )
  
  const handleSubmit = (e) => {
    e.preventDefault()
    
    // Use recommended values if available
    const energyAmount = recommendations?.recommended_listing_amount || 
                        e.target.energyAmount.value
    const pricePerKwh = recommendations?.recommended_price_per_kwh || 
                        e.target.pricePerKwh.value
    
    createListing.mutate({
      prosumer: prosumerId,
      energy_amount: energyAmount,
      price_per_kwh: pricePerKwh,
    })
  }
  
  return (
    <form onSubmit={handleSubmit}>
      {/* Form fields with recommended values pre-filled */}
      {recommendations && (
        <div className="bg-blue-50 p-3 rounded mb-4">
          <p>Recommended: {recommendations.recommended_listing_amount} kWh</p>
          <p>Confidence: {recommendations.confidence}</p>
        </div>
      )}
      {/* ... rest of form */}
    </form>
  )
}
```

## 6. Error Handling Examples

### Backend Error Handling

```python
# backend/apps/energy_trading/views.py
from rest_framework.views import exception_handler
from rest_framework.response import Response
import logging

logger = logging.getLogger(__name__)

def custom_exception_handler(exc, context):
    """Custom exception handler with detailed logging."""
    response = exception_handler(exc, context)
    
    if response is not None:
        # Log error
        logger.error(f"API error: {exc}", exc_info=True)
        
        # Custom error response
        custom_response_data = {
            'error': 'An error occurred',
            'detail': str(exc),
        }
        response.data = custom_response_data
    
    return response

# Blockchain error handling
try:
    result = web3_service.contract.functions.createEnergyListing(...).transact(...)
except ValueError as e:
    # Contract validation error
    logger.error(f"Contract validation error: {e}")
    return Response({'error': 'Invalid listing parameters'}, status=400)
except Exception as e:
    # Network or other error
    logger.error(f"Blockchain error: {e}")
    # Queue for retry
    queue_blockchain_transaction(listing_id, 'create_listing')
    return Response({'error': 'Blockchain transaction queued'}, status=202)
```

### Frontend Error Handling

```javascript
// frontend/src/services/api.js
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Unauthorized - redirect to login
      localStorage.removeItem('auth_token')
      window.location.href = '/login'
    } else if (error.response?.status >= 500) {
      // Server error - show user-friendly message
      toast.error('Server error. Please try again later.')
    } else if (error.response?.data?.error) {
      // Show API error message
      toast.error(error.response.data.error)
    }
    return Promise.reject(error)
  }
)
```

## 7. Testing Integration

### Integration Test Example

```python
# backend/tests/integration/test_simulation_integration.py
from django.test import TestCase
from backend.services.simulation_ingestion import ingest_simulation_data

class SimulationIntegrationTest(TestCase):
    def test_ingest_simulation_data(self):
        """Test ingesting simulation data."""
        json_file = 'simulation/outputs/results/test_data.json'
        stats = ingest_simulation_data(json_file, create_prosumers=True)
        
        self.assertEqual(stats['errors'], 0)
        self.assertGreater(stats['created'], 0)
```

These code examples demonstrate the integration patterns for all Wattrix modules. Adjust paths and configurations according to your specific setup.

