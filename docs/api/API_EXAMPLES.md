# Wattrix API Examples

## Authentication

All API endpoints (except public ones) require authentication using Token Authentication.

### Get Authentication Token
```bash
POST /api/users/api-token-auth/
Content-Type: application/json

{
  "username": "your_username",
  "password": "your_password"
}
```

**Response:**
```json
{
  "token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"
}
```

Use this token in subsequent requests:
```
Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b
```

---

## Energy Data Endpoints

### 1. Create Energy Data Entry

**Request:**
```bash
POST /api/energy/energy-data/
Authorization: Token <your-token>
Content-Type: application/json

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

### 2. List Energy Data

**Request:**
```bash
GET /api/energy/energy-data/?prosumer_id=1&start_date=2024-01-01&end_date=2024-01-31
Authorization: Token <your-token>
```

**Response:**
```json
{
  "count": 30,
  "next": "http://localhost:8000/api/energy/energy-data/?page=2",
  "previous": null,
  "results": [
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
  ]
}
```

### 3. Get Energy Data Summary

**Request:**
```bash
GET /api/energy/energy-data/summary/?prosumer_id=1
Authorization: Token <your-token>
```

**Response:**
```json
{
  "total_generated": 150.5,
  "total_consumed": 120.3,
  "total_surplus": 30.2,
  "total_records": 30
}
```

---

## Prosumer Endpoints

### 1. List Prosumers

**Request:**
```bash
GET /api/energy/prosumers/
Authorization: Token <your-token>
```

**Response:**
```json
{
  "count": 10,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "user": {
        "id": 1,
        "username": "john_doe",
        "email": "john@example.com",
        "first_name": "John",
        "last_name": "Doe"
      },
      "username": "john_doe",
      "blockchain_prosumer_id": 123,
      "house_address": "123 Main St, City, Country",
      "wallet_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
      "is_active": true,
      "total_energy_generated": "150.500",
      "total_energy_consumed": "120.300",
      "total_energy_sold": "25.000",
      "total_energy_bought": "10.000",
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-15T10:00:00Z"
    }
  ]
}
```

### 2. Get Prosumer Statistics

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

---

## Energy Listings Endpoints

### 1. Create Energy Listing

**Request:**
```bash
POST /api/energy/listings/
Authorization: Token <your-token>
Content-Type: application/json

{
  "prosumer": 1,
  "energy_amount": 10.5,
  "price_per_kwh": 1000000000000000,
  "expires_at": "2024-01-20T23:59:59Z"
}
```

**Response:**
```json
{
  "id": 1,
  "blockchain_listing_id": null,
  "prosumer_id": 1,
  "username": "john_doe",
  "house_address": "123 Main St, City, Country",
  "energy_amount": "10.500",
  "available_amount": "10.500",
  "price_per_kwh": "1000000000000000",
  "is_active": true,
  "created_at": "2024-01-15T10:00:00Z",
  "expires_at": "2024-01-20T23:59:59Z",
  "blockchain_tx_hash": null
}
```

### 2. List Active Listings

**Request:**
```bash
GET /api/energy/listings/?active_only=true
Authorization: Token <your-token>
```

**Response:**
```json
{
  "count": 5,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "blockchain_listing_id": 456,
      "prosumer_id": 1,
      "username": "john_doe",
      "house_address": "123 Main St, City, Country",
      "energy_amount": "10.500",
      "available_amount": "8.200",
      "price_per_kwh": "1000000000000000",
      "is_active": true,
      "created_at": "2024-01-15T10:00:00Z",
      "expires_at": "2024-01-20T23:59:59Z",
      "blockchain_tx_hash": "0x..."
    }
  ]
}
```

---

## Transaction Endpoints

### 1. List Transactions

**Request:**
```bash
GET /api/energy/transactions/?prosumer_id=1&start_date=2024-01-01
Authorization: Token <your-token>
```

**Response:**
```json
{
  "count": 5,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "blockchain_transaction_id": 789,
      "listing_id": 1,
      "buyer_id": 2,
      "buyer_username": "jane_smith",
      "seller_id": 1,
      "seller_username": "john_doe",
      "energy_amount": "2.300",
      "total_price": "2300000000000000",
      "price_per_kwh": "1000000000000000",
      "timestamp": "2024-01-15T11:00:00Z",
      "blockchain_tx_hash": "0x...",
      "created_at": "2024-01-15T11:00:01Z"
    }
  ]
}
```

---

## Blockchain Endpoints

### 1. Check Blockchain Status

**Request:**
```bash
GET /api/blockchain/status/
Authorization: Token <your-token>
```

**Response:**
```json
{
  "connected": true,
  "chain_id": 80001,
  "contract_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"
}
```

### 2. Get Prosumer Blockchain ID

**Request:**
```bash
GET /api/blockchain/prosumer-id/
Authorization: Token <your-token>
```

**Response:**
```json
{
  "prosumer_id": 1,
  "blockchain_prosumer_id": 123,
  "wallet_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"
}
```

### 3. Get Listing from Blockchain

**Request:**
```bash
GET /api/blockchain/listings/456/
Authorization: Token <your-token>
```

**Response:**
```json
{
  "id": 456,
  "seller_id": 123,
  "seller_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
  "energy_amount": 10500000000000000000,
  "price_per_kwh": 1000000000000000,
  "created_at": 1705315200,
  "expires_at": 1705708800,
  "is_active": true,
  "available_amount": 8200000000000000000
}
```

---

## Error Responses

All endpoints return standard HTTP status codes and error formats:

**400 Bad Request:**
```json
{
  "field_name": ["Error message"]
}
```

**401 Unauthorized:**
```json
{
  "detail": "Authentication credentials were not provided."
}
```

**404 Not Found:**
```json
{
  "detail": "Not found."
}
```

**500 Internal Server Error:**
```json
{
  "error": "Error message"
}
```

