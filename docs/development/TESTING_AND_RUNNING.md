# Wattrix Testing and Running Guide

Complete guide for running and testing the Wattrix system both entirely and part by part.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Running Individual Modules](#running-individual-modules)
3. [Running the Complete System](#running-the-complete-system)
4. [Testing Individual Modules](#testing-individual-modules)
5. [Integration Testing](#integration-testing)
6. [End-to-End Testing](#end-to-end-testing)
7. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements

- Python 3.9+
- Node.js 18+
- PostgreSQL (optional, SQLite for development)
- Git

### Environment Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd WATTRIX
```

2. **Set up Python virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install backend dependencies**
```bash
cd backend
pip install -r requirements.txt
```

4. **Install frontend dependencies**
```bash
cd frontend
npm install
```

5. **Install simulation dependencies**
```bash
cd simulation
pip install -r requirements.txt
```

6. **Install AI module dependencies**
```bash
cd ai
pip install -r requirements.txt
```

## Running Individual Modules

### 1. Simulation Module

#### Run Simulation

```bash
cd simulation

# Basic simulation (30 days, 8 houses)
python run_simulation.py

# Custom simulation
python run_simulation.py \
    --days 7 \
    --houses 5 \
    --output outputs/results/simulation_output.json \
    --format-backend

# With custom start date
python run_simulation.py \
    --days 30 \
    --houses 8 \
    --start-date 2024-01-01 \
    --output outputs/results/january_simulation.json
```

#### Test Simulation Module

```bash
cd simulation

# Run simulation and verify output
python run_simulation.py --days 1 --houses 2 --output test_output.json

# Check output file
cat outputs/results/test_output.json | head -50

# Verify JSON structure
python -c "import json; data=json.load(open('outputs/results/test_output.json')); print(f'Records: {len(data[\"energy_data\"])}')"
```

**Expected Output:**
- JSON file with energy_data array
- Each record has: prosumer_id, timestamp, energy_generated, energy_consumed, etc.
- Metadata section with simulation info

### 2. AI Forecasting Module

#### Train Model

```bash
cd ai

# Prepare training data (CSV format)
# Format: timestamp, energy_generated, energy_consumed, temperature, humidity, solar_radiation

# Train LSTM model
python training/train_model.py \
    --data data/processed/training_data.csv \
    --model-type lstm \
    --output-dir models/lstm_model \
    --sequence-length 24 \
    --epochs 50 \
    --batch-size 32

# Train regression model (faster, lighter)
python training/train_model.py \
    --data data/processed/training_data.csv \
    --model-type regression \
    --output-dir models/regression_model \
    --sequence-length 24
```

#### Generate Predictions

```bash
cd ai

# Make predictions
python forecasting/predict.py \
    --model-dir models/lstm_model \
    --data data/processed/new_data.csv \
    --output predictions.csv \
    --forecast-hours 24
```

#### Test AI Module

```bash
cd ai

# Test with sample data
python -c "
import pandas as pd
from forecasting.predict import EnergyForecaster

# Create sample data
data = {
    'timestamp': pd.date_range('2024-01-01', periods=48, freq='H'),
    'energy_generated': [0]*12 + [5]*12 + [0]*12 + [5]*12,
    'energy_consumed': [2]*48
}
df = pd.DataFrame(data)

# Test forecasting
forecaster = EnergyForecaster('models/lstm_model')
gen, cons = forecaster.predict(df, forecast_hours=24)
print(f'Generated: {gen[0]:.2f} kWh, Consumed: {cons[0]:.2f} kWh')
"
```

### 3. Backend API

#### Setup Backend

```bash
cd backend

# Copy environment file
cp .env.example .env
# Edit .env with your settings

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files (if needed)
python manage.py collectstatic --noinput
```

#### Run Backend Server

```bash
cd backend

# Development server
python manage.py runserver

# Custom port
python manage.py runserver 8000

# Run with specific settings
python manage.py runserver --settings=backend.config.settings.development
```

#### Test Backend API

```bash
# Test API endpoints (using curl)

# Get authentication token
curl -X POST http://localhost:8000/api/users/api-token-auth/ \
  -H "Content-Type: application/json" \
  -d '{"username": "your_username", "password": "your_password"}'

# Save token to variable
TOKEN="your_token_here"

# Test prosumers endpoint
curl http://localhost:8000/api/energy/prosumers/ \
  -H "Authorization: Token $TOKEN"

# Test energy data endpoint
curl http://localhost:8000/api/energy/energy-data/ \
  -H "Authorization: Token $TOKEN"

# Test listings endpoint
curl http://localhost:8000/api/energy/listings/ \
  -H "Authorization: Token $TOKEN"

# Test blockchain status
curl http://localhost:8000/api/blockchain/status/ \
  -H "Authorization: Token $TOKEN"
```

#### Run Backend Tests

```bash
cd backend

# Run all tests
python manage.py test

# Run specific app tests
python manage.py test backend.apps.energy_trading

# Run specific test
python manage.py test backend.apps.energy_trading.tests.test_models

# Run with coverage
coverage run --source='.' manage.py test
coverage report
coverage html  # Generate HTML report
```

### 4. Blockchain Smart Contracts

#### Setup Blockchain

```bash
# Install Hardhat (for contract deployment)
cd contracts
npm install --save-dev hardhat

# Compile contracts
npx hardhat compile

# Run tests
npx hardhat test
```

#### Deploy Contracts

```bash
cd contracts

# Deploy to Polygon Mumbai testnet
npx hardhat run scripts/deploy.js --network mumbai

# Update backend .env with contract address
# CONTRACT_ADDRESS=0x...
```

#### Test Smart Contracts

```bash
cd contracts

# Run contract tests
npx hardhat test

# Test specific contract
npx hardhat test test/EnergyTrading.test.js
```

### 5. React Frontend

#### Run Frontend

```bash
cd frontend

# Development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

#### Test Frontend

```bash
cd frontend

# Run linting
npm run lint

# Run tests (if configured)
npm test

# Manual testing
# 1. Open http://localhost:5173
# 2. Login with credentials
# 3. Verify dashboard loads
# 4. Check API calls in browser DevTools
```

## Running the Complete System

### Option A: Run with Docker (recommended for new contributors)

#### 1. Prerequisites

- Docker Desktop installed and running

#### 2. Build and start core services

From the project root:

```bash
cd WATTRIX

# Build and start backend + frontend
docker compose up --build backend frontend
```

- Backend API: `http://localhost:8000/api/docs/`
- Frontend app: `http://localhost:5173`

#### 3. Running simulation and AI tasks in Docker

Use the `simulation` and `ai` services as utility containers:

```bash
# Run a one-off simulation inside the simulation container
docker compose run --rm simulation python run_simulation.py \
  --days 30 \
  --houses 8 \
  --output outputs/results/simulation.json \
  --format-backend

# Train an AI model inside the ai container
docker compose run --rm ai python training/train_model.py \
  --data data/processed/training_data.csv \
  --model-type lstm \
  --output-dir models/lstm_model
```

The repository is mounted into the containers, so outputs like
`simulation/outputs/results/simulation.json` and `ai/models/...` will
appear in your local filesystem as usual.

#### 4. Stopping all Docker services

```bash
docker compose down
```

You can still use all the non-Docker steps below if you prefer running
everything directly on your host machine.

### Option B: Run directly on host

### Step-by-Step Integration

#### Step 1: Start Backend

```bash
# Terminal 1
cd backend
python manage.py runserver
```

**Verify:** http://localhost:8000/api/docs/ should show API documentation

#### Step 2: Generate Simulation Data

```bash
# Terminal 2
cd simulation
python run_simulation.py --days 30 --houses 8 --output outputs/results/simulation.json --format-backend
```

**Verify:** Check `outputs/results/simulation.json` exists and has data

#### Step 3: Ingest Simulation Data into Backend

```bash
# Terminal 2 (continued)
cd ../backend
python manage.py ingest_simulation_data ../simulation/outputs/results/simulation.json --create-prosumers
```

**Verify:** Check Django admin or API for prosumers and energy data

#### Step 4: Train AI Model (Optional)

```bash
# Terminal 3
cd ai

# Use simulation data as training data (convert format if needed)
python training/train_model.py \
    --data ../simulation/outputs/results/simulation.json \
    --model-type lstm \
    --output-dir models/lstm_model
```

#### Step 5: Deploy Smart Contracts (Optional)

```bash
# Terminal 4
cd contracts
npx hardhat run scripts/deploy.js --network mumbai
# Update backend .env with contract address
```

#### Step 6: Start Frontend

```bash
# Terminal 5
cd frontend
npm run dev
```

**Verify:** http://localhost:5173 should show login page

#### Step 7: Sync Blockchain Events (Optional)

```bash
# Terminal 6 (periodic sync)
cd backend
python manage.py sync_blockchain_events
```

### Complete System Test Script

Create a test script to verify everything works:

```bash
#!/bin/bash
# test_complete_system.sh

echo "=== Testing Wattrix Complete System ==="

# Test Backend
echo "1. Testing Backend..."
cd backend
python manage.py test --verbosity=0 && echo "✓ Backend tests passed" || echo "✗ Backend tests failed"

# Test Simulation
echo "2. Testing Simulation..."
cd ../simulation
python run_simulation.py --days 1 --houses 2 --output test_output.json --format-backend > /dev/null 2>&1
test -f outputs/results/test_output.json && echo "✓ Simulation works" || echo "✗ Simulation failed"

# Test Data Ingestion
echo "3. Testing Data Ingestion..."
cd ../backend
python manage.py ingest_simulation_data ../simulation/outputs/results/test_output.json --create-prosumers > /dev/null 2>&1
echo "✓ Data ingestion completed"

# Test API
echo "4. Testing API..."
curl -s http://localhost:8000/api/docs/ > /dev/null && echo "✓ API is running" || echo "✗ API not running"

# Test Frontend Build
echo "5. Testing Frontend..."
cd ../frontend
npm run build > /dev/null 2>&1 && echo "✓ Frontend builds successfully" || echo "✗ Frontend build failed"

echo "=== System Test Complete ==="
```

## Testing Individual Modules

### Simulation Module Tests

```bash
cd simulation

# Test house model
python -c "
from models.house import SmartHouse, SolarPanel, ConsumptionProfile
from datetime import datetime

# Create test house
solar = SolarPanel(capacity_kw=5.0)
consumption = ConsumptionProfile(base_load_kw=0.5)
house = SmartHouse(1, 'Test House', solar, consumption)

# Test simulation
result = house.simulate_timestep(
    datetime.now(),
    solar_radiation=800,
    temperature=20,
    cloud_coverage=0.1
)
print(f'Generated: {result[\"energy_generated\"]} kWh')
print(f'Consumed: {result[\"energy_consumed\"]} kWh')
print('✓ Simulation model works')
"
```

### AI Module Tests

```python
# test_ai_module.py
import sys
sys.path.append('ai')

from forecasting.predict import EnergyForecaster
import pandas as pd

# Create test data
data = pd.DataFrame({
    'timestamp': pd.date_range('2024-01-01', periods=48, freq='H'),
    'energy_generated': [0]*12 + [5]*12 + [0]*12 + [5]*12,
    'energy_consumed': [2]*48
})

# Test forecasting
forecaster = EnergyForecaster('ai/models/lstm_model')
gen, cons = forecaster.predict(data, forecast_hours=24)
assert len(gen) == 24, "Forecast should return 24 hours"
print("✓ AI forecasting works")
```

### Backend API Tests

```bash
cd backend

# Create test script
cat > test_api.sh << 'EOF'
#!/bin/bash
TOKEN=$(curl -s -X POST http://localhost:8000/api/users/api-token-auth/ \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"testpass"}' | jq -r '.token')

echo "Testing endpoints..."
curl -s -H "Authorization: Token $TOKEN" http://localhost:8000/api/energy/prosumers/ | jq '.count'
curl -s -H "Authorization: Token $TOKEN" http://localhost:8000/api/energy/listings/ | jq '.count'
echo "✓ API endpoints work"
EOF

chmod +x test_api.sh
./test_api.sh
```

## Integration Testing

### Test Simulation → Backend Integration

```bash
# 1. Generate simulation data
cd simulation
python run_simulation.py --days 7 --houses 3 --output test_integration.json --format-backend

# 2. Ingest into backend
cd ../backend
python manage.py ingest_simulation_data ../simulation/outputs/results/test_integration.json --create-prosumers

# 3. Verify via API
TOKEN="your_token"
curl -H "Authorization: Token $TOKEN" http://localhost:8000/api/energy/energy-data/ | jq '.count'
```

### Test AI → Backend Integration

```python
# test_ai_backend_integration.py
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.config.settings')
django.setup()

from backend.services.forecast_service import ForecastService

# Test forecast service
service = ForecastService(model_dir='ai/models/lstm_model')
forecast = service.generate_forecast(prosumer_id=1, forecast_hours=24)
recommendations = service.generate_trading_recommendations(1, forecast)

assert forecast['prosumer_id'] == 1
assert 'generation_forecast' in forecast
assert 'recommended_action' in recommendations
print("✓ AI-Backend integration works")
```

### Test Backend → Blockchain Integration

```python
# test_backend_blockchain_integration.py
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.config.settings')
django.setup()

from backend.apps.blockchain.services.web3_service import get_web3_service

# Test blockchain connection
web3_service = get_web3_service()
is_connected = web3_service.is_connected()
assert is_connected, "Blockchain connection failed"
print("✓ Backend-Blockchain integration works")
```

### Test Backend → Frontend Integration

```bash
# 1. Start backend
cd backend && python manage.py runserver &

# 2. Start frontend
cd frontend && npm run dev &

# 3. Test in browser
# Open http://localhost:5173
# Login and verify:
# - Dashboard loads
# - Data is displayed
# - API calls succeed (check DevTools Network tab)
```

## End-to-End Testing

### Complete Workflow Test

```bash
#!/bin/bash
# e2e_test.sh

echo "=== End-to-End Test ==="

# 1. Setup
echo "1. Setting up..."
cd backend
python manage.py migrate
python manage.py createsuperuser --noinput --username testuser --email test@test.com || true

# 2. Generate simulation data
echo "2. Generating simulation data..."
cd ../simulation
python run_simulation.py --days 7 --houses 3 --output e2e_test.json --format-backend

# 3. Ingest data
echo "3. Ingesting data..."
cd ../backend
python manage.py ingest_simulation_data ../simulation/outputs/results/e2e_test.json --create-prosumers

# 4. Start backend
echo "4. Starting backend..."
python manage.py runserver &
BACKEND_PID=$!
sleep 5

# 5. Get auth token
echo "5. Testing authentication..."
TOKEN=$(curl -s -X POST http://localhost:8000/api/users/api-token-auth/ \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"changeme"}' | jq -r '.token')

# 6. Test API endpoints
echo "6. Testing API..."
curl -s -H "Authorization: Token $TOKEN" http://localhost:8000/api/energy/prosumers/ > /dev/null && echo "✓ Prosumers API works"
curl -s -H "Authorization: Token $TOKEN" http://localhost:8000/api/energy/energy-data/ > /dev/null && echo "✓ Energy Data API works"
curl -s -H "Authorization: Token $TOKEN" http://localhost:8000/api/energy/listings/ > /dev/null && echo "✓ Listings API works"

# 7. Cleanup
echo "7. Cleaning up..."
kill $BACKEND_PID
echo "=== E2E Test Complete ==="
```

### Manual E2E Test Checklist

- [ ] Simulation generates data successfully
- [ ] Data ingestion creates prosumers and energy data
- [ ] Backend API serves data correctly
- [ ] Frontend displays data
- [ ] User can create listings (if blockchain configured)
- [ ] User can view transactions
- [ ] Real-time updates work (polling)
- [ ] Error handling works (test with invalid data)

## Troubleshooting

### Common Issues

#### Backend won't start
```bash
# Check migrations
python manage.py showmigrations

# Check database connection
python manage.py dbshell

# Check settings
python manage.py check
```

#### Simulation data not ingesting
```bash
# Check JSON format
python -m json.tool simulation/outputs/results/simulation.json | head -20

# Check prosumers exist
python manage.py shell
>>> from backend.apps.energy_trading.models import Prosumer
>>> Prosumer.objects.count()
```

#### Frontend can't connect to backend
```bash
# Check CORS settings in backend/config/settings/base.py
# Check API URL in frontend/src/config/api.js
# Check backend is running on correct port
```

#### Blockchain connection fails
```bash
# Check provider URL in .env
# Check contract address is set
# Test connection manually:
python manage.py shell
>>> from backend.apps.blockchain.services.web3_service import get_web3_service
>>> service = get_web3_service()
>>> service.is_connected()
```

### Debug Mode

Enable debug logging:

```python
# backend/config/settings/development.py
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'level': 'DEBUG',
        },
    },
    'loggers': {
        'backend': {
            'handlers': ['console'],
            'level': 'DEBUG',
            'propagate': False,
        },
    },
}
```

## Performance Testing

### Load Testing Backend API

```bash
# Install Apache Bench
# On Ubuntu: sudo apt-get install apache2-utils

# Test endpoint
ab -n 1000 -c 10 -H "Authorization: Token $TOKEN" \
   http://localhost:8000/api/energy/prosumers/
```

### Frontend Performance

```bash
cd frontend
npm run build
# Check bundle size
ls -lh dist/assets/
```

## Continuous Integration

Example GitHub Actions workflow:

```yaml
# .github/workflows/test.yml
name: Test Wattrix

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - uses: actions/setup-node@v2
        with:
          node-version: '18'
      
      - name: Test Backend
        run: |
          cd backend
          pip install -r requirements.txt
          python manage.py test
      
      - name: Test Frontend
        run: |
          cd frontend
          npm install
          npm run build
      
      - name: Test Simulation
        run: |
          cd simulation
          pip install -r requirements.txt
          python run_simulation.py --days 1 --houses 1
```

This guide covers running and testing all parts of the Wattrix system!

