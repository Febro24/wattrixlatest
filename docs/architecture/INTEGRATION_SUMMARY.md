# Wattrix System Integration Summary

Quick reference guide for integrating all Wattrix modules.

## Quick Start Integration Steps

### 1. Simulation → Backend

```bash
# Run simulation
cd simulation
python run_simulation.py --days 30 --houses 8 --output outputs/results/data.json --format-backend

# Ingest into backend
cd ../backend
python manage.py ingest_simulation_data ../simulation/outputs/results/data.json --create-prosumers
```

### 2. AI Forecasting Setup

```bash
# Train AI model (if not already done)
cd ai
python training/train_model.py --data data/processed/training_data.csv --model-type lstm --output-dir models/lstm_model

# Model will be used automatically by ForecastService
```

### 3. Blockchain Event Sync

```bash
# Manual sync (can be automated with cron/celery)
python manage.py sync_blockchain_events

# Set up periodic sync (add to crontab or celerybeat)
# */5 * * * * cd /path/to/wattrix/backend && python manage.py sync_blockchain_events
```

### 4. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

## Data Flow Quick Reference

```
SIMULATION → JSON → BACKEND DB → API → FRONTEND
                ↓
            INGESTION SERVICE

AI FORECASTING ← HISTORICAL DATA ← BACKEND DB
                ↓
            FORECAST SERVICE → RECOMMENDATIONS → FRONTEND

BLOCKCHAIN ← BACKEND API ← USER ACTION (Frontend)
    ↓
EVENT LISTENER → BACKEND DB → API → FRONTEND (Real-time)
```

## Key Integration Points

1. **Simulation Data**: `backend/services/simulation_ingestion.py`
2. **AI Forecasts**: `backend/services/forecast_service.py`
3. **Blockchain Events**: `backend/apps/blockchain/services/event_listener.py`
4. **Frontend API**: `frontend/src/services/api.js`

## Common Workflows

### Creating a Listing with Forecast

1. User requests forecast (Frontend → Backend)
2. Backend calls AI forecasting module
3. Forecast + recommendations returned to Frontend
4. User creates listing based on recommendations
5. Listing saved to Backend DB
6. Listing synced to Blockchain
7. Event listener updates DB from blockchain events
8. Frontend refetches and displays updated listing

### Trading Energy

1. Buyer selects listing (Frontend)
2. Purchase request sent (Frontend → Backend)
3. Backend validates and calls blockchain contract
4. Blockchain executes trade and emits event
5. Event listener syncs transaction to DB
6. Both buyer/seller dashboards update (Frontend polling)

### Real-time Updates

1. Blockchain event emitted
2. Event listener (polling every 5 min) captures event
3. Database updated
4. Frontend React Query refetches (every 15-30 sec)
5. Dashboard components re-render

## Error Handling Checklist

- ✅ Simulation data validation before ingestion
- ✅ AI model fallback to simple heuristics
- ✅ Blockchain transaction retry with queue
- ✅ API error handling with user-friendly messages
- ✅ Frontend error boundaries and loading states
- ✅ Database transaction rollback on errors

## Performance Tips

- Use bulk operations for simulation ingestion
- Cache AI forecasts (they don't change frequently)
- Index database columns used in queries
- Use React Query caching to reduce API calls
- Batch blockchain event sync (sync multiple events at once)

## Monitoring

- Log all integration points
- Track API response times
- Monitor blockchain transaction success rates
- Alert on sync failures
- Dashboard for system health

For detailed information, see:
- `docs/architecture/INTEGRATION.md` - Complete integration guide
- `docs/architecture/INTEGRATION_CODE_EXAMPLES.md` - Code examples

