# Wattrix Backend

Django REST Framework backend for Wattrix - Peer-to-peer renewable energy trading platform.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Copy environment file:
```bash
cp .env.example .env
```

3. Update `.env` with your configuration values.

4. Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

5. Create superuser:
```bash
python manage.py createsuperuser
```

6. Run development server:
```bash
python manage.py runserver
```

## API Endpoints

### Energy Trading
- `GET /api/energy/prosumers/` - List all prosumers
- `GET /api/energy/prosumers/{id}/` - Get prosumer details
- `GET /api/energy/prosumers/{id}/stats/` - Get prosumer statistics
- `GET /api/energy/energy-data/` - List energy data
- `POST /api/energy/energy-data/` - Create energy data entry
- `GET /api/energy/listings/` - List energy listings
- `POST /api/energy/listings/` - Create energy listing
- `GET /api/energy/transactions/` - List transactions

### Blockchain
- `GET /api/blockchain/status/` - Check blockchain connection
- `GET /api/blockchain/prosumer-id/` - Get blockchain prosumer ID
- `GET /api/blockchain/listings/{id}/` - Get listing from blockchain
- `GET /api/blockchain/transactions/{id}/` - Get transaction from blockchain

### API Documentation
- `GET /api/docs/` - Swagger UI
- `GET /api/redoc/` - ReDoc

## Example API Request/Response

### Create Energy Data
**Request:**
```bash
POST /api/energy/energy-data/
Content-Type: application/json
Authorization: Token <your-token>

{
  "prosumer": 1,
  "timestamp": "2024-01-15T10:00:00Z",
  "energy_generated": 5.5,
  "energy_consumed": 3.2
}
```

**Response:**
```json
{
  "id": 1,
  "prosumer_id": 1,
  "username": "john_doe",
  "timestamp": "2024-01-15T10:00:00Z",
  "energy_generated": "5.500",
  "energy_consumed": "3.200",
  "energy_surplus": "2.300",
  "created_at": "2024-01-15T10:00:01Z"
}
```

### Get Prosumer Statistics
**Request:**
```bash
GET /api/energy/prosumers/1/stats/
Authorization: Token <your-token>
```

**Response:**
```json
{
  "prosumer_id": 1,
  "total_energy_generated": 150.5,
  "total_energy_consumed": 120.3,
  "total_energy_sold": 25.0,
  "total_energy_bought": 10.0,
  "recent_generated": 50.5,
  "recent_consumed": 40.3,
  "active_listings": 2,
  "total_transactions": 5
}
```

## Project Structure

```
backend/
├── apps/
│   ├── users/          # User management
│   ├── energy_trading/ # Core energy trading models and APIs
│   ├── blockchain/     # Web3 integration
│   ├── marketplace/    # Marketplace functionality
│   └── analytics/      # Analytics and reporting
├── config/
│   └── settings/       # Environment-based settings
├── services/           # Business logic services
├── utils/              # Utility functions
└── requirements.txt    # Python dependencies
```

