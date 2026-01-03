# Wattrix Frontend

React (Vite) dashboard for Wattrix - Peer-to-peer renewable energy trading platform.

## Features

- **House-wise Energy Display**: View energy generation and consumption for each house
- **Energy Surplus/Deficit Visualization**: Real-time charts showing energy balance
- **Buy/Sell Actions**: Create listings and purchase energy from other prosumers
- **CO₂ Savings & Earnings**: Track environmental impact and financial gains
- **Real-time Updates**: Automatic data refresh from backend APIs

## Tech Stack

- **React 18** - UI library
- **Vite** - Build tool and dev server
- **React Router** - Routing
- **React Query** - Data fetching and caching
- **Recharts** - Charting library
- **Tailwind CSS** - Styling
- **Axios** - HTTP client

## Installation

```bash
npm install
```

## Development

```bash
npm run dev
```

The application will be available at `http://localhost:5173`

## Build

```bash
npm run build
```

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── dashboard/          # Dashboard components
│   │   │   ├── EnergyChart.jsx
│   │   │   ├── EnergyOverview.jsx
│   │   │   ├── HouseList.jsx
│   │   │   ├── ListingPanel.jsx
│   │   │   ├── CreateListingModal.jsx
│   │   │   └── StatsCards.jsx
│   │   └── layout/             # Layout components
│   │       └── Header.jsx
│   ├── pages/                  # Page components
│   │   ├── Dashboard.jsx
│   │   └── Login.jsx
│   ├── services/               # API services
│   │   └── api.js
│   ├── config/                 # Configuration
│   │   └── api.js
│   ├── utils/                  # Utility functions
│   ├── App.jsx                 # Main app component
│   ├── main.jsx                # Entry point
│   └── index.css               # Global styles
├── package.json
├── vite.config.js
├── tailwind.config.js
└── README.md
```

## Key Components

### Dashboard (`pages/Dashboard.jsx`)
Main dashboard page that orchestrates all components and manages state.

### EnergyChart (`components/dashboard/EnergyChart.jsx`)
Time-series chart showing energy generation, consumption, and surplus over time.

### EnergyOverview (`components/dashboard/EnergyOverview.jsx`)
Overview panel showing generation vs consumption and trading statistics.

### HouseList (`components/dashboard/HouseList.jsx`)
List of all houses with quick stats and selection functionality.

### ListingPanel (`components/dashboard/ListingPanel.jsx`)
Displays active energy listings and allows creating new listings.

### StatsCards (`components/dashboard/StatsCards.jsx`)
Aggregate statistics cards showing total generation, consumption, CO₂ savings, and earnings.

## API Integration

The frontend communicates with the Django backend through the API service layer (`services/api.js`).

### Authentication
- Token-based authentication
- Token stored in localStorage
- Automatic token injection in API requests

### Real-time Updates
- React Query handles data fetching and caching
- Automatic refetch intervals:
  - Prosumers: 30 seconds
  - Energy data: 30 seconds
  - Listings: 15 seconds

### Endpoints Used
- `GET /api/energy/prosumers/` - Get all prosumers
- `GET /api/energy/prosumers/{id}/stats/` - Get prosumer statistics
- `GET /api/energy/energy-data/` - Get energy data
- `GET /api/energy/listings/` - Get active listings
- `POST /api/energy/listings/` - Create new listing
- `POST /api/users/api-token-auth/` - Authenticate user

## Environment Variables

Create a `.env` file in the frontend directory:

```env
VITE_API_BASE_URL=http://localhost:8000/api
```

## Features in Detail

### Energy Generation & Consumption
- Real-time display of energy generation and consumption per house
- Visual comparison with progress bars
- Time-series charts for historical trends

### Energy Surplus & Deficit
- Clear visualization of net energy (generation - consumption)
- Color-coded indicators (green for surplus, red for deficit)
- Surplus/deficit tracking over time

### Buy/Sell Actions
- Create energy listings with price and quantity
- Browse active listings from other prosumers
- Buy energy directly from listings (UI ready, backend integration needed)

### CO₂ Savings & Earnings
- Automatic calculation of CO₂ savings (0.5 kg per kWh of renewable energy)
- Earnings calculation based on energy sold (configurable price per kWh)
- Aggregate statistics across all houses

### Real-time Updates
- Automatic data refresh at configured intervals
- React Query handles caching and background updates
- Optimistic updates for better UX

## Styling

Tailwind CSS is used for styling with a custom color palette:
- Primary: Green shades for energy/environmental theme
- Energy colors:
  - Generated: Green (#10b981)
  - Consumed: Orange (#f59e0b)
  - Surplus: Blue (#3b82f6)
  - Deficit: Red (#ef4444)

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## License

MIT License

