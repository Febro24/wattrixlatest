# Wattrix Project Folder Structure

## Overview
Clean, scalable folder structure for a blockchain-based peer-to-peer renewable energy trading system.

---

## Root Directory Structure

```
WATTRIX/
├── frontend/                 # React frontend application (Vite)
├── backend/                  # Django REST API backend
├── contracts/                # Solidity smart contracts
├── ai/                       # AI forecasting module (Python)
├── simulation/               # Simulation module
├── docs/                     # Project documentation
├── scripts/                  # Deployment and utility scripts
├── config/                   # Shared configuration files
├── tests/                    # End-to-end and integration tests
├── README.md                 # Project overview
└── .gitignore               # Git ignore rules
```

---

## Detailed Folder Explanations

### `/frontend/`
React frontend application built with Vite.

- **`src/components/`** - Reusable React components (buttons, forms, cards, etc.)
- **`src/views/`** - Page-level view components (Dashboard, Trading, Profile, etc.)
- **`src/pages/`** - Route-level page components
- **`src/services/`** - API service layer for backend communication
- **`src/utils/`** - Utility functions (formatters, validators, helpers)
- **`src/hooks/`** - Custom React hooks
- **`src/context/`** - React Context providers (Auth, Theme, State management)
- **`src/assets/`** - Static assets
  - `images/` - Image files
  - `fonts/` - Font files
  - `styles/` - Global styles, themes, CSS modules
- **`src/config/`** - Frontend configuration (API endpoints, constants)
- **`public/`** - Static public assets (favicon, robots.txt, etc.)
- **`tests/`** - Frontend unit and integration tests
- **`docs/`** - Frontend-specific documentation

---

### `/backend/`
Django REST Framework backend API.

- **`apps/`** - Django applications (modular business logic)
  - `users/` - User authentication and management
  - `energy_trading/` - Core trading logic and transactions
  - `blockchain/` - Blockchain integration and smart contract interactions
  - `marketplace/` - Marketplace functionality (orders, listings)
  - `analytics/` - Data analytics and reporting
- **`config/`** - Django settings and configuration
  - `settings/` - Environment-specific settings (dev, staging, prod)
  - `urls.py` - URL routing
  - `wsgi.py` / `asgi.py` - WSGI/ASGI configuration
- **`core/`** - Core backend functionality
  - Custom base models, managers, serializers
  - Shared business logic
- **`services/`** - Business logic services (external APIs, complex operations)
- **`utils/`** - Backend utility functions
- **`middleware/`** - Custom middleware
- **`migrations/`** - Django database migrations
- **`management/commands/`** - Custom Django management commands
- **`tests/`** - Backend tests
  - `unit/` - Unit tests
  - `integration/` - Integration tests
  - `fixtures/` - Test data fixtures

---

### `/contracts/`
Solidity smart contracts for blockchain functionality.

- **`contracts/`** - Solidity source files
  - `core/` - Core contracts (EnergyToken, TradingProtocol)
  - `marketplace/` - Marketplace contracts (OrderBook, Auction)
  - `tokens/` - Token contracts (ERC20, ERC721 for energy certificates)
  - `utilities/` - Utility contracts (libraries, modifiers)
- **`scripts/`** - Deployment and interaction scripts
- **`migrations/`** - Contract deployment migrations and versions
- **`test/`** - Smart contract tests (Hardhat/Truffle)
- **`artifacts/`** - Compiled contract artifacts (ABIs, bytecode)
- **`openzeppelin/`** - OpenZeppelin contract dependencies (if not using npm)

---

### `/ai/`
AI/ML module for energy forecasting.

- **`models/`** - Trained model files and model definitions
- **`training/`** - Training scripts and pipelines
- **`forecasting/`** - Forecasting service and prediction logic
- **`data/`** - Data storage
  - `raw/` - Raw datasets
  - `processed/` - Preprocessed data
  - `features/` - Feature-engineered datasets
- **`notebooks/`** - Jupyter notebooks for exploration and analysis
- **`utils/`** - ML utilities (data loaders, preprocessors, evaluators)
- **`tests/`** - AI module tests

---

### `/simulation/`
Simulation engine for testing and modeling.

- **`scenarios/`** - Simulation scenario definitions
- **`engines/`** - Simulation engine implementations
- **`models/`** - Simulation models (market models, agent models)
- **`outputs/`** - Simulation results
  - `logs/` - Simulation logs
  - `results/` - Result data files
  - `visualizations/` - Generated charts and graphs
- **`config/`** - Simulation configuration files
- **`tests/`** - Simulation module tests

---

### `/docs/`
Project documentation.

- **`api/`** - API documentation (OpenAPI/Swagger specs)
- **`architecture/`** - System architecture diagrams and docs
- **`deployment/`** - Deployment guides and procedures
- **`user_guides/`** - User documentation and tutorials
- **`development/`** - Developer guides (setup, contributing, coding standards)

---

### `/scripts/`
Utility and deployment scripts.

- **`deployment/`** - Deployment scripts (Docker, CI/CD)
- **`setup/`** - Setup and installation scripts
- **`utils/`** - General utility scripts

---

### `/config/`
Shared configuration files.

- **`environments/`** - Environment-specific configs (dev, staging, prod)
- **`secrets/`** - Secrets management (encrypted or template files)

---

### `/tests/`
Cross-module and end-to-end tests.

- **`e2e/`** - End-to-end tests
- **`integration/`** - Integration tests spanning multiple modules

---

## Naming Conventions

- **Files**: `kebab-case` for config files, `PascalCase` for React components, `snake_case` for Python files
- **Folders**: `snake_case` (Python/Django convention) or `kebab-case` (frontend convention)
- **Constants**: `UPPER_SNAKE_CASE`
- **Classes**: `PascalCase`
- **Functions/Variables**: `camelCase` (JavaScript) or `snake_case` (Python)

---

## Key Design Principles

1. **Modularity**: Each major component (frontend, backend, contracts, AI) is self-contained
2. **Separation of Concerns**: Clear separation between UI, business logic, blockchain, and ML
3. **Scalability**: Structure supports growth with apps/modules pattern
4. **Testability**: Dedicated test folders at each level
5. **Configuration Management**: Centralized and environment-aware configs
6. **Documentation**: Comprehensive docs organized by purpose

