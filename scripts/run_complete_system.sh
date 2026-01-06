#!/bin/bash
# Script to run the complete Wattrix system

set -e

echo "=========================================="
echo "Starting Wattrix Complete System"
echo "=========================================="
echo ""

# Configuration
BACKEND_PORT=8000
FRONTEND_PORT=5173
SIMULATION_DAYS=30
SIMULATION_HOUSES=8

# Function to check if port is in use
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "Port $1 is already in use"
        return 1
    fi
    return 0
}

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "Shutting down services..."
    kill $BACKEND_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    exit
}

trap cleanup EXIT INT TERM

# 1. Check prerequisites
echo "1. Checking prerequisites..."
command -v python3 >/dev/null 2>&1 || { echo "Python3 required but not installed. Aborting."; exit 1; }
command -v node >/dev/null 2>&1 || { echo "Node.js required but not installed. Aborting."; exit 1; }
echo "✓ Prerequisites OK"
echo ""

# 2. Setup backend
echo "2. Setting up backend..."
cd backend

# Activate virtual environment if exists
if [ -d "../venv" ]; then
    source ../venv/bin/activate 2>/dev/null || source ../venv/Scripts/activate 2>/dev/null || true
fi

# Check if migrations needed
if [ -f "manage.py" ]; then
    echo "Running migrations..."
    python3 manage.py migrate --noinput 2>/dev/null || echo "Migrations may need attention"
    
    # Create superuser if doesn't exist (non-interactive)
    echo "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.filter(username='admin').exists() or User.objects.create_superuser('admin', 'admin@wattrix.com', 'admin123')" | python3 manage.py shell 2>/dev/null || true
fi

cd ..
echo "✓ Backend setup complete"
echo ""

# 3. Generate simulation data (optional)
read -p "Generate simulation data? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "3. Generating simulation data..."
    cd simulation
    python3 run_simulation.py \
        --days $SIMULATION_DAYS \
        --houses $SIMULATION_HOUSES \
        --output outputs/results/simulation_$(date +%Y%m%d_%H%M%S).json \
        --format-backend
    SIMULATION_FILE=$(ls -t outputs/results/simulation_*.json | head -1)
    echo "✓ Simulation data generated: $SIMULATION_FILE"
    
    # Ingest into backend
    read -p "Ingest simulation data into backend? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        cd ../backend
        python3 manage.py ingest_simulation_data "../$SIMULATION_FILE" --create-prosumers
        echo "✓ Data ingested into backend"
    fi
    cd ..
fi
echo ""

# 4. Start backend
echo "4. Starting backend server..."
cd backend
check_port $BACKEND_PORT || { echo "Backend port $BACKEND_PORT is in use. Please stop the service or change the port."; exit 1; }

python3 manage.py runserver $BACKEND_PORT > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
echo "Backend PID: $BACKEND_PID"

# Wait for backend to start
echo "Waiting for backend to start..."
sleep 5
if curl -s http://localhost:$BACKEND_PORT/api/docs/ > /dev/null 2>&1; then
    echo "✓ Backend is running on http://localhost:$BACKEND_PORT"
else
    echo "✗ Backend failed to start. Check logs/backend.log"
    exit 1
fi
cd ..
echo ""

# 5. Start frontend
echo "5. Starting frontend server..."
cd frontend
check_port $FRONTEND_PORT || { echo "Frontend port $FRONTEND_PORT is in use. Please stop the service or change the port."; exit 1; }

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "Installing frontend dependencies..."
    npm install
fi

npm run dev > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "Frontend PID: $FRONTEND_PID"

# Wait for frontend to start
echo "Waiting for frontend to start..."
sleep 5
if curl -s http://localhost:$FRONTEND_PORT > /dev/null 2>&1; then
    echo "✓ Frontend is running on http://localhost:$FRONTEND_PORT"
else
    echo "⚠ Frontend may still be starting. Check logs/frontend.log"
fi
cd ..
echo ""

# 6. Display information
echo "=========================================="
echo "Wattrix System is Running"
echo "=========================================="
echo ""
echo "Backend API:    http://localhost:$BACKEND_PORT"
echo "API Docs:       http://localhost:$BACKEND_PORT/api/docs/"
echo "Frontend:       http://localhost:$FRONTEND_PORT"
echo ""
echo "Default Credentials:"
echo "  Username: admin"
echo "  Password: admin123"
echo ""
echo "Logs:"
echo "  Backend:  logs/backend.log"
echo "  Frontend: logs/frontend.log"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Keep script running
wait

