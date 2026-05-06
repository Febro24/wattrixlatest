# WATTRIX

Wattrix is an AI-driven peer-to-peer renewable energy trading platform that enables prosumers to buy and sell surplus solar energy directly using blockchain smart contracts designed for EVM-compatible networks like Polygon (currently utilizing a local Ganache blockchain for development). The system integrates a bidirectional LSTM neural network for short-term energy forecasting, a Python-based multi-house simulation engine, and a Django REST API backend for marketplace logic. A React-based frontend features a modern, responsive landing page and an interactive dashboard providing real-time monitoring, on-chain/off-chain synchronized wallet management, and AI-driven trading recommendations, while CO2 savings are tracked for every completed trade. The platform delivers a transparent, decentralized, and intelligent solution for residential energy trading without the need for centralized intermediaries.

## 🚀 Quick Start

### Complete System Setup

```bash
# 1. Clone repository
git clone <repository-url>
cd WATTRIX

python -m venv venv
venv\Scripts\activate
pip install -r backend/requirements.txt
pip install -r simulation/requirements.txt
pip install -r ai/requirements.txt


# 2. Run complete system test
bash scripts/test_system.sh

# 3. Start complete system
bash scripts/run_complete_system.sh
```

For detailed instructions, see [Testing and Running Guide](docs/development/TESTING_AND_RUNNING.md).

## 📁 Project Structure

```
WATTRIX/
├── frontend/          # React (Vite) dashboard
├── backend/           # Django REST API
├── contracts/         # Solidity smart contracts
├── ai/                # AI forecasting module
├── simulation/        # Energy simulation module
├── docs/              # Documentation
└── scripts/           # Utility scripts
```

## 🧩 Modules

### 1. Simulation Module
Generates realistic energy data for testing and development.

```bash
cd simulation
python run_simulation.py --days 30 --houses 8
```

### 2. AI Forecasting Module
Predicts energy generation and consumption using LSTM models.

```bash
cd ai
python training/train_model.py --data data/training.csv --model-type lstm
python forecasting/predict.py --model-dir models/lstm_model --data data/new.csv
```

### 3. Backend API
Django REST Framework API for data management and blockchain integration.

```bash
cd backend
python manage.py migrate
python manage.py runserver
```

### 4. Blockchain Smart Contracts
Solidity contracts for energy trading on Polygon.

```bash
cd contracts
npx hardhat compile
npx hardhat test
```

### 5. React Frontend
Interactive dashboard for monitoring and trading.

```bash
cd frontend
npm install
npm run dev
```

## 🔗 Integration

All modules are integrated and work together:

- **Simulation** → **Backend**: Data ingestion service
- **AI Forecasting** → **Backend**: Forecast service with trading recommendations
- **Backend** ↔ **Blockchain**: Web3 integration and event syncing
- **Backend** → **Frontend**: REST API with real-time updates

See [Integration Guide](docs/architecture/INTEGRATION.md) for details.

## 📚 Documentation

- [Folder Structure](FOLDER_STRUCTURE.md) - Project organization
- [Testing Guide](docs/development/TESTING_AND_RUNNING.md) - How to run and test
- [Integration Guide](docs/architecture/INTEGRATION.md) - System integration
- [API Documentation](docs/api/API_EXAMPLES.md) - API examples
- [Backend Guide](backend/README.md) - Backend setup and usage
- [Frontend Guide](frontend/README.md) - Frontend setup and usage

## 🧪 Testing

### Individual Module Testing

```bash
# Test simulation
cd simulation && python run_simulation.py --days 1 --houses 2

# Test backend
cd backend && python manage.py test

# Test frontend
cd frontend && npm run build
```

### Integration Testing

```bash
# Run integration tests
bash scripts/test_system.sh
```

### End-to-End Testing

See [Testing Guide](docs/development/TESTING_AND_RUNNING.md) for complete E2E test procedures.

## 🛠️ Development

### Prerequisites

- Python 3.9+
- Node.js 18+
- PostgreSQL (optional, SQLite for development)
- Git

### Setup Development Environment

```bash
# Python virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt
pip install -r simulation/requirements.txt
pip install -r ai/requirements.txt

# Frontend
cd frontend && npm install
```

## 🚢 Deployment

See [Deployment Guide](docs/deployment/) for production deployment instructions.

## 📄 License

MIT License

## 🤝 Contributing

Contributions are welcome! Please see [Development Guide](docs/development/) for coding standards and contribution guidelines.

## 📞 Support

For issues and questions:
- Check [Documentation](docs/)
- Review [Troubleshooting Guide](docs/development/TESTING_AND_RUNNING.md#troubleshooting)
- Open an issue on GitHub

---

**Built with ❤️ for sustainable energy trading**
