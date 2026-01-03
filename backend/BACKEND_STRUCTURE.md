# Wattrix Backend Structure

## Overview
Django REST Framework backend for Wattrix - Peer-to-peer renewable energy trading platform.

## Folder Structure

```
backend/
├── apps/                          # Django applications
│   ├── users/                    # User management
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   └── urls.py
│   ├── energy_trading/           # Core energy trading functionality
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── models.py             # Prosumer, EnergyData, EnergyListing, Transaction
│   │   ├── serializers.py        # DRF serializers
│   │   ├── views.py              # ViewSets and API views
│   │   └── urls.py               # URL routing
│   ├── blockchain/               # Blockchain/Web3 integration
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   └── web3_service.py   # Web3 service for contract interaction
│   │   ├── views.py              # Blockchain API views
│   │   └── urls.py               # URL routing
│   ├── marketplace/              # Marketplace functionality
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   └── urls.py
│   └── analytics/                # Analytics and reporting
│       ├── __init__.py
│       ├── apps.py
│       └── urls.py
├── config/                        # Django configuration
│   ├── __init__.py
│   ├── settings/                 # Environment-based settings
│   │   ├── __init__.py
│   │   ├── base.py               # Base settings
│   │   ├── development.py        # Development settings
│   │   ├── staging.py            # Staging settings
│   │   └── production.py         # Production settings
│   ├── urls.py                   # Root URL configuration
│   ├── wsgi.py                   # WSGI config
│   └── asgi.py                   # ASGI config
├── core/                          # Core functionality (shared)
├── services/                      # Business logic services
├── utils/                         # Utility functions
├── middleware/                    # Custom middleware
├── management/                    # Management commands
│   └── commands/
├── tests/                         # Tests
│   ├── unit/
│   ├── integration/
│   └── fixtures/
├── manage.py                      # Django management script
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment variables template
└── README.md                      # Backend documentation
```

## Key Components

### Models (energy_trading/models.py)
- **Prosumer**: Represents a house/prosumer with blockchain integration
- **EnergyData**: Stores historical energy generation and consumption
- **EnergyListing**: Energy listings synced with blockchain
- **Transaction**: Trading transactions synced with blockchain

### Services (blockchain/services/web3_service.py)
- **Web3Service**: Handles all blockchain interactions
  - Connect to Polygon testnet
  - Register prosumers on blockchain
  - Query listings and transactions
  - Interact with EnergyTrading smart contract

### API Endpoints

#### Energy Trading
- `GET /api/energy/prosumers/` - List prosumers
- `GET /api/energy/prosumers/{id}/` - Get prosumer details
- `GET /api/energy/prosumers/{id}/stats/` - Get prosumer statistics
- `GET /api/energy/energy-data/` - List energy data
- `POST /api/energy/energy-data/` - Create energy data
- `GET /api/energy/listings/` - List energy listings
- `POST /api/energy/listings/` - Create listing
- `GET /api/energy/transactions/` - List transactions

#### Blockchain
- `GET /api/blockchain/status/` - Check connection
- `GET /api/blockchain/prosumer-id/` - Get blockchain prosumer ID
- `GET /api/blockchain/listings/{id}/` - Get listing from blockchain
- `GET /api/blockchain/transactions/{id}/` - Get transaction from blockchain

## Configuration

### Environment Variables
- `SECRET_KEY`: Django secret key
- `DEBUG`: Debug mode (True/False)
- `DJANGO_ENVIRONMENT`: Environment (development/staging/production)
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`: Database config
- `WEB3_PROVIDER_URL`: Blockchain provider URL
- `CONTRACT_ADDRESS`: Smart contract address
- `WEB3_PRIVATE_KEY`: Private key for transactions (optional)
- `CHAIN_ID`: Blockchain chain ID (80001 for Polygon Mumbai)

### Settings Structure
- **base.py**: Common settings for all environments
- **development.py**: Development-specific settings (SQLite, debug=True)
- **staging.py**: Staging settings (PostgreSQL)
- **production.py**: Production settings (PostgreSQL, security hardening)

## Database Models

### Prosumer
- Links to Django User
- Stores blockchain prosumer ID
- Tracks total energy generated/consumed/sold/bought

### EnergyData
- Time-series data for generation and consumption
- Calculates energy surplus automatically
- Indexed for efficient queries

### EnergyListing
- Synced with blockchain listings
- Tracks available amount (prevents double-spending)
- Supports expiration dates

### Transaction
- Records all energy trades
- Links to blockchain transactions
- Indexed for efficient queries by buyer/seller

## Web3 Integration

The `Web3Service` class provides:
- Connection management to Polygon testnet
- Smart contract interaction (read/write)
- Event listening capabilities
- Transaction signing (requires private key)

## Authentication

Uses Token Authentication:
- Get token: `POST /api/users/api-token-auth/`
- Use token: `Authorization: Token <token>`

## API Documentation

- Swagger UI: `/api/docs/`
- ReDoc: `/api/redoc/`

Generated automatically using drf-yasg.

