# Wattrix System Integration - Complete

This document describes the complete integration of the Wattrix energy trading system, connecting the simulation engine, backend, and frontend into a real working system.

## Overview

The system now supports:
1. **Automatic simulation data persistence** - Simulation runs automatically persist data to the backend database
2. **Real-time energy trading** - Users can request energy with price limits
3. **Automatic trade matching** - System finds best sellers (lowest price) and executes trades atomically
4. **Real-time dashboard updates** - Dashboard automatically reflects all changes

## What Was Implemented

### Backend Changes

#### 1. Database Model Updates
- **Prosumer Model**: Added `energy_balance` field to track energy received from trades
- **Migration Required**: Run `python backend/manage.py makemigrations` and `python backend/manage.py migrate`

#### 2. Trading Service (`backend/services/trading_service.py`)
- `find_eligible_sellers()`: Finds sellers with surplus energy and price ≤ max price
- `execute_trade()`: Atomically executes trades:
  - Deducts seller surplus
  - Updates listing available amount
  - Adds to buyer energy balance
  - Updates seller/buyer totals
  - Records transaction

#### 3. API Endpoints
- **POST `/api/energy/request/`**: Request energy
  ```json
  {
    "buyer_id": 1,
    "required_units": 5.5,
    "max_price_per_kwh": 1000000000000000
  }
  ```
- **GET `/api/energy/request/`**: Get eligible sellers
  - Query params: `required_units`, `max_price_per_kwh`, `exclude_prosumer_id`

#### 4. Simulation Persistence Service (`backend/services/simulation_persistence.py`)
- Automatically persists simulation data to database
- Creates prosumers if they don't exist
- Auto-creates listings for prosumers with surplus

### Frontend Changes

#### 1. New Components
- **EnergyRequestModal** (`frontend/src/components/dashboard/EnergyRequestModal.jsx`)
  - Form to request energy (units + max price)
  - Validates inputs and shows errors
  - Auto-refreshes dashboard after successful trade

- **TransactionHistory** (`frontend/src/components/dashboard/TransactionHistory.jsx`)
  - Displays transaction history for selected prosumer
  - Shows buy/sell transactions with details
  - Auto-refreshes every 15 seconds

#### 2. Updated Components
- **Dashboard**: Added "Request Energy" button and transaction history
- **EnergyOverview**: Shows energy balance from trades
- **API Service**: Added `energyRequestAPI` for energy requests

### Simulation Integration

#### Updated `simulation/run_simulation.py`
- Added `--persist-to-backend` flag to automatically persist data
- Added `--auto-create-listings` flag (default: True) to create listings
- Simulation data is automatically formatted and persisted to database

## Usage

### 1. Run Simulation with Auto-Persistence

```bash
# From project root
cd simulation
python run_simulation.py --days 7 --houses 8 --persist-to-backend --auto-create-listings
```

This will:
- Run simulation for 7 days with 8 houses
- Automatically persist all data to backend database
- Create prosumers if they don't exist
- Auto-create listings for prosumers with surplus

### 2. Request Energy from Dashboard

1. Open the dashboard
2. Select a house (prosumer)
3. Click "Request Energy" button
4. Enter:
   - **Required Units**: Amount of energy needed (kWh)
   - **Max Price**: Maximum price per kWh (wei)
5. Click "Request Energy"

The system will:
- Find eligible sellers (surplus ≥ required units, price ≤ max price)
- Choose best seller (lowest price)
- Execute trade atomically
- Update dashboard automatically

### 3. View Transaction History

- Transaction history is displayed below the energy chart
- Shows all buy/sell transactions for the selected prosumer
- Auto-refreshes every 15 seconds

## Database Migration

**Important**: You must run migrations to add the new `energy_balance` field:

```bash
# From project root
python backend/manage.py makemigrations energy_trading
python backend/manage.py migrate
```

## API Examples

### Request Energy

```bash
curl -X POST http://localhost:8000/api/energy/request/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "buyer_id": 1,
    "required_units": 5.5,
    "max_price_per_kwh": 1000000000000000
  }'
```

### Get Eligible Sellers

```bash
curl -X GET "http://localhost:8000/api/energy/request/?required_units=5.5&max_price_per_kwh=1000000000000000" \
  -H "Authorization: Token YOUR_TOKEN"
```

## System Flow

### Simulation → Database
1. Simulation runs and generates data
2. If `--persist-to-backend` flag is set, data is automatically persisted
3. Prosumers are created if they don't exist
4. Energy data records are created/updated
5. Listings are auto-created for prosumers with surplus

### Energy Request → Trade Execution
1. User submits energy request (units + max price)
2. Backend finds eligible sellers
3. System chooses best seller (lowest price)
4. Trade is executed atomically:
   - Seller surplus deducted
   - Listing available amount updated
   - Buyer energy balance increased
   - Transaction recorded
5. Dashboard automatically refreshes

### Dashboard Updates
- Prosumer stats refresh every 30 seconds
- Listings refresh every 15 seconds
- Transaction history refreshes every 15 seconds
- After trade execution, all queries are invalidated and refreshed

## Key Features

### Atomic Trade Execution
All trade operations are wrapped in a database transaction to ensure:
- Seller surplus is deducted
- Buyer balance is increased
- Transaction is recorded
- All or nothing - if any step fails, entire trade is rolled back

### Automatic Listing Creation
When simulation data is persisted:
- Prosumers with positive surplus automatically get listings
- Default price: 1000000000000000 wei (0.001 ETH) per kWh
- Listings are updated as surplus changes

### Real-time Updates
- Dashboard uses React Query with automatic refetching
- After trades, queries are invalidated to force refresh
- All data stays synchronized

## Testing

### Test Energy Request
1. Run simulation with `--persist-to-backend`
2. Open dashboard
3. Select a prosumer with surplus
4. Request energy from another prosumer
5. Verify:
   - Trade appears in transaction history
   - Buyer energy balance increases
   - Seller surplus decreases
   - Listing available amount decreases

## Troubleshooting

### Migration Errors
If you get migration errors:
```bash
python backend/manage.py makemigrations energy_trading
python backend/manage.py migrate
```

### No Eligible Sellers
- Ensure simulation has been run with `--persist-to-backend`
- Check that prosumers have positive surplus in latest energy data
- Verify listings exist and are active
- Check that seller prices are within buyer's max price

### Dashboard Not Updating
- Check browser console for errors
- Verify API endpoints are accessible
- Check that React Query is properly configured
- Try manually refreshing the page

## Next Steps

The system is now fully integrated and functional. You can:
1. Run simulations to generate data
2. Request energy through the dashboard
3. View real-time transaction history
4. Monitor energy balances and trading statistics

All components are connected and working together as a real system!
