# Wattrix System Integration

Complete integration guide for all Wattrix modules: Simulation, AI Forecasting, Backend APIs, Blockchain, and React Frontend.

## System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         REACT FRONTEND                           │
│  (Dashboard, Charts, Trading Interface, Real-time Updates)      │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTP/REST API
                             │ WebSocket (Future)
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      DJANGO BACKEND API                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ Energy Data  │  │ Listings &   │  │ Blockchain   │         │
│  │ Management   │  │ Transactions │  │ Integration  │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└────────┬───────────────────┬───────────────────┬───────────────┘
         │                   │                   │
         │                   │                   │
    ┌────▼────┐         ┌────▼────┐        ┌────▼────┐
    │         │         │         │        │         │
┌───▼─────────▼──┐ ┌───▼─────────▼──┐ ┌───▼─────────▼──┐
│   SIMULATION   │ │  AI FORECASTING│ │   BLOCKCHAIN    │
│     MODULE     │ │     MODULE     │ │   (Polygon)     │
│                │ │                │ │                 │
│ - House Models │ │ - LSTM Models  │ │ - Smart         │
│ - Weather Gen  │ │ - Predictions  │ │   Contracts     │
│ - Data Export  │ │ - Training     │ │ - Events        │
└────────────────┘ └────────────────┘ └────────────────┘
```

## Data Flow Overview

### 1. Simulation → Backend → Frontend

```
Simulation Module
    │
    │ Generates energy data (JSON)
    ▼
Backend API (Data Ingestion)
    │
    │ Stores in PostgreSQL
    ▼
Backend API (REST Endpoints)
    │
    │ Serves to frontend
    ▼
React Frontend
    │
    │ Displays charts & metrics
    ▼
User Dashboard
```

### 2. AI Forecasting → Backend → Trading Decisions

```
Historical Energy Data (Backend DB)
    │
    │
    ▼
AI Forecasting Module
    │
    │ Predicts future generation/consumption
    ▼
Forecast Results → Backend API
    │
    │ Stores predictions
    ▼
Trading Recommendation Engine
    │
    │ Suggests optimal listing prices/quantities
    ▼
User Creates Listing (Frontend)
    │
    │
    ▼
Blockchain Smart Contract
```

### 3. Blockchain Events → Backend → Frontend

```
Blockchain Transaction
    │
    │ Event emitted (EnergyTraded, etc.)
    ▼
Backend Event Listener (Web3)
    │
    │ Syncs to database
    ▼
Backend Database Updated
    │
    │ Real-time notification
    ▼
React Frontend (React Query refetch)
    │
    │
    ▼
Dashboard Updates
```

## End-to-End Workflows

### Workflow 1: Initial Setup and Data Generation

1. **Simulation runs** and generates energy data for houses
2. **Data ingestion service** imports simulation data into backend
3. **Backend stores** data in PostgreSQL (EnergyData model)
4. **Frontend fetches** data via REST API
5. **Dashboard displays** historical energy patterns

### Workflow 2: AI Forecasting and Trading Recommendations

1. **Backend collects** historical energy data
2. **AI forecasting module** processes data and generates predictions
3. **Predictions stored** in backend (new Forecast model)
4. **Trading recommendation engine** analyzes predictions
5. **Frontend displays** forecast and recommendations
6. **User creates listing** based on forecast
7. **Listing stored** in backend and synced to blockchain

### Workflow 3: Energy Trading Flow

1. **User creates listing** (Frontend → Backend API)
2. **Backend validates** and stores listing
3. **Backend calls** blockchain smart contract (createEnergyListing)
4. **Smart contract** emits EnergyListingCreated event
5. **Event listener** captures event and updates database
6. **Frontend polls/refetches** and displays new listing
7. **Buyer purchases** energy (Frontend → Backend → Blockchain)
8. **Smart contract** executes trade and emits EnergyTraded event
9. **Event listener** syncs transaction to database
10. **Both buyer and seller** dashboards update in real-time

### Workflow 4: Real-time Updates

1. **Blockchain event** emitted (via smart contract)
2. **Backend event listener** (polling or webhook) detects event
3. **Database updated** with latest transaction/listing data
4. **Frontend React Query** automatically refetches (polling interval)
5. **Dashboard components** re-render with new data
6. **Users see** real-time updates

## Integration Points

### 1. Simulation → Backend Integration

**Location**: `backend/services/simulation_ingestion.py`

**Purpose**: Import simulation data into backend database

**Data Format**: JSON from simulation output

**Process**:
- Read simulation JSON file
- Map to EnergyData model
- Bulk create database records
- Link to Prosumer records

### 2. AI Forecasting → Backend Integration

**Location**: `backend/services/forecast_service.py`

**Purpose**: Generate predictions and integrate with trading logic

**Process**:
- Fetch historical energy data
- Call AI forecasting module
- Store predictions
- Generate trading recommendations

### 3. Backend → Blockchain Integration

**Location**: `backend/apps/blockchain/services/web3_service.py`

**Purpose**: Sync backend state with blockchain

**Process**:
- Listen to blockchain events
- Update database when events occur
- Handle transaction receipts
- Error handling and retries

### 4. Blockchain Events → Frontend Integration

**Location**: React Query polling + Backend API endpoints

**Purpose**: Real-time dashboard updates

**Process**:
- Frontend polls backend APIs at intervals
- Backend serves latest data from database
- React Query handles caching and refetching
- Components automatically update

## Error Handling Strategy

### 1. Simulation Errors
- **Invalid data format**: Validation errors logged, skip invalid records
- **Missing prosumer**: Create placeholder or skip record
- **Database errors**: Retry with exponential backoff

### 2. AI Forecasting Errors
- **Model not found**: Fallback to simple regression or show error
- **Insufficient data**: Minimum data threshold check
- **Prediction failures**: Graceful degradation, show historical data

### 3. Blockchain Integration Errors
- **Network errors**: Retry with exponential backoff, queue transactions
- **Contract errors**: Log detailed error, notify user
- **Event listener failures**: Periodic restart, health checks
- **Transaction failures**: Rollback database changes, notify user

### 4. API Errors
- **Authentication failures**: Redirect to login, clear tokens
- **Rate limiting**: Exponential backoff, queue requests
- **Timeout errors**: Increase timeout, show user-friendly message
- **Validation errors**: Display field-specific errors to user

### 5. Frontend Errors
- **Network failures**: Show offline indicator, retry on reconnect
- **Data parsing errors**: Fallback to default values, log error
- **Component errors**: Error boundaries catch and display gracefully

## Data Flow Diagram (Text-based)

```
┌─────────────────────────────────────────────────────────────────────────┐
│                            WATTRIX DATA FLOW                            │
└─────────────────────────────────────────────────────────────────────────┘

PHASE 1: DATA GENERATION
─────────────────────────
Simulation Module
    │
    ├─→ Generates Energy Data (JSON)
    │   │
    │   └─→ [timestamp, house_id, generation, consumption, ...]
    │
    └─→ Ingestion Service
        │
        └─→ Backend Database (PostgreSQL)
            │
            ├─→ EnergyData table
            ├─→ Prosumer table
            └─→ EnergyListing table (initial)

PHASE 2: AI PREDICTIONS
────────────────────────
Backend Database
    │
    ├─→ Historical Energy Data
    │   │
    │   └─→ AI Forecasting Module
    │       │
    │       ├─→ LSTM Model Prediction
    │       │   │
    │       │   └─→ Forecast Results
    │       │       │
    │       │       └─→ Backend Database (Forecast table)
    │       │
    │       └─→ Trading Recommendations
    │           │
    │           └─→ Optimal Listing Price/Quantity

PHASE 3: USER INTERACTION
──────────────────────────
React Frontend
    │
    ├─→ User Views Dashboard
    │   │
    │   ├─→ Fetches Energy Data (GET /api/energy/energy-data/)
    │   ├─→ Fetches Forecasts (GET /api/analytics/forecasts/)
    │   └─→ Fetches Listings (GET /api/energy/listings/)
    │
    ├─→ User Creates Listing
    │   │
    │   └─→ POST /api/energy/listings/
    │       │
    │       ├─→ Backend Validates & Stores
    │       │   │
    │       │   └─→ Database (EnergyListing)
    │       │
    │       └─→ Backend Calls Blockchain
    │           │
    │           └─→ Smart Contract (createEnergyListing)
    │               │
    │               ├─→ Blockchain Transaction
    │               └─→ Event: EnergyListingCreated

PHASE 4: TRADING EXECUTION
───────────────────────────
React Frontend (Buyer)
    │
    └─→ User Clicks "Buy" on Listing
        │
        └─→ POST /api/energy/listings/{id}/buy/
            │
            └─→ Backend Processes Purchase
                │
                ├─→ Validates Listing & Balance
                │
                └─→ Calls Blockchain Smart Contract
                    │
                    └─→ buyEnergy(listingId, amount)
                        │
                        ├─→ Blockchain Transaction
                        │   │
                        │   ├─→ Payment Transfer
                        │   └─→ Event: EnergyTraded
                        │
                        └─→ Backend Event Listener
                            │
                            ├─→ Captures EnergyTraded Event
                            │
                            └─→ Updates Database
                                │
                                ├─→ Transaction record
                                ├─→ Listing available_amount
                                └─→ Prosumer statistics

PHASE 5: REAL-TIME UPDATES
───────────────────────────
Blockchain Event
    │
    └─→ Event Listener (Backend)
        │
        └─→ Database Updated
            │
            └─→ React Query Polling (Frontend)
                │
                ├─→ Refetches /api/energy/listings/
                ├─→ Refetches /api/energy/transactions/
                └─→ Refetches /api/energy/prosumers/{id}/stats/
                    │
                    └─→ Dashboard Updates
                        │
                        ├─→ Listing Panel (new/updated listings)
                        ├─→ Transaction History (new transactions)
                        └─→ Stats Cards (updated totals)
```

## Module Dependencies

```
Frontend
  └─→ Backend API (REST)
        │
        ├─→ Database (PostgreSQL)
        │
        ├─→ Blockchain Service (Web3)
        │     └─→ Polygon Network
        │
        ├─→ Simulation Data Ingestion
        │     └─→ Simulation Module
        │
        └─→ AI Forecast Service
              └─→ AI Forecasting Module
                    └─→ Historical Data (Database)
```

## Synchronization Strategy

### Database ↔ Blockchain Sync

1. **Initial Sync**: Backend queries blockchain for all existing data
2. **Event-Based Sync**: Listen to blockchain events and update database
3. **Periodic Sync**: Cron job periodically syncs any missed events
4. **Conflict Resolution**: Blockchain is source of truth for transactions

### Real-time Updates

1. **Polling**: Frontend polls backend APIs at 15-30 second intervals
2. **React Query**: Handles caching and automatic refetching
3. **Optimistic Updates**: Frontend updates UI immediately, syncs later
4. **WebSocket** (Future): Real-time push notifications from backend

## Security Considerations

1. **Authentication**: Token-based auth for all API requests
2. **Authorization**: Users can only access their own prosumer data
3. **Blockchain Transactions**: Private keys stored securely (env vars)
4. **Data Validation**: Input validation at API and contract levels
5. **Error Messages**: Don't expose sensitive information in errors

## Performance Optimizations

1. **Database Indexing**: Indexes on timestamp, prosumer_id, etc.
2. **Caching**: React Query caches API responses
3. **Batch Operations**: Bulk create/update where possible
4. **Lazy Loading**: Frontend loads data on demand
5. **Pagination**: Large datasets paginated

## Monitoring and Logging

1. **Application Logs**: Structured logging for all operations
2. **Error Tracking**: Centralized error logging
3. **Performance Metrics**: API response times, blockchain tx times
4. **Health Checks**: Endpoints for system health monitoring

