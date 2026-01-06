# Backend Setup Guide

## Quick Start

### Important: Run Commands from Project Root

**Always run Django commands from the WATTRIX root directory, not from inside the `backend` folder.**

```bash
# ✅ CORRECT - From WATTRIX root
cd D:\git\WATTRIX
python backend/manage.py runserver

# ❌ WRONG - From backend directory
cd backend
python manage.py runserver  # This will fail with ModuleNotFoundError
```

## Setup Steps

### 1. Install Dependencies

```bash
# From WATTRIX root
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy environment file
cp .env.example .env

# Edit .env with your settings
# For development, SQLite is used by default
```

### 3. Run Migrations

```bash
# From WATTRIX root
python backend/manage.py makemigrations
python backend/manage.py migrate
```

### 4. Create Superuser

```bash
# From WATTRIX root
python backend/manage.py createsuperuser
```

### 5. Run Server

```bash
# From WATTRIX root
python backend/manage.py runserver

# Server will start on http://localhost:8000
```

## Common Commands

All commands should be run from WATTRIX root:

```bash
# Run server
python backend/manage.py runserver

# Run tests
python backend/manage.py test

# Create migrations
python backend/manage.py makemigrations

# Apply migrations
python backend/manage.py migrate

# Django shell
python backend/manage.py shell

# Ingest simulation data
python backend/manage.py ingest_simulation_data ../simulation/outputs/results/data.json --create-prosumers

# Sync blockchain events
python backend/manage.py sync_blockchain_events
```

## Troubleshooting

### ModuleNotFoundError: No module named 'backend'

**Solution:** Run commands from the WATTRIX root directory, not from inside `backend`.

See [FIXING_PYTHON_PATH.md](../docs/development/FIXING_PYTHON_PATH.md) for detailed solutions.

### Database Issues

```bash
# Check database connection
python backend/manage.py dbshell

# Show migrations status
python backend/manage.py showmigrations
```

### Port Already in Use

```bash
# Use different port
python backend/manage.py runserver 8001
```


