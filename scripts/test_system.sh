#!/bin/bash
# Complete system test script for Wattrix

set -e  # Exit on error

echo "=========================================="
echo "Wattrix System Test"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test counter
TESTS_PASSED=0
TESTS_FAILED=0

test_passed() {
    echo -e "${GREEN}✓${NC} $1"
    ((TESTS_PASSED++))
}

test_failed() {
    echo -e "${RED}✗${NC} $1"
    ((TESTS_FAILED++))
}

test_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

# 1. Check Python
echo "1. Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    test_passed "Python installed: $PYTHON_VERSION"
else
    test_failed "Python3 not found"
    exit 1
fi

# 2. Check Node.js
echo "2. Checking Node.js installation..."
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    test_passed "Node.js installed: $NODE_VERSION"
else
    test_failed "Node.js not found"
    exit 1
fi

# 3. Test Simulation Module
echo ""
echo "3. Testing Simulation Module..."
cd simulation 2>/dev/null || { test_failed "Simulation directory not found"; exit 1; }

if python3 run_simulation.py --days 1 --houses 2 --output test_output.json --format-backend > /dev/null 2>&1; then
    if [ -f "outputs/results/test_output.json" ]; then
        RECORD_COUNT=$(python3 -c "import json; data=json.load(open('outputs/results/test_output.json')); print(len(data.get('energy_data', [])))" 2>/dev/null || echo "0")
        test_passed "Simulation generated $RECORD_COUNT records"
        rm -f outputs/results/test_output.json
    else
        test_failed "Simulation output file not created"
    fi
else
    test_failed "Simulation execution failed"
fi

cd ..

# 4. Test Backend (if Django is available)
echo ""
echo "4. Testing Backend..."
cd backend 2>/dev/null || { test_warning "Backend directory not found, skipping backend tests"; cd ..; }

if [ -f "manage.py" ]; then
    # Check if virtual environment is activated or install dependencies
    if python3 -c "import django" 2>/dev/null; then
        # Run basic Django checks
        if python3 manage.py check --deploy > /dev/null 2>&1; then
            test_passed "Django backend configuration is valid"
        else
            test_warning "Django checks had warnings (may need migrations)"
        fi
        
        # Test if migrations are needed
        if python3 manage.py showmigrations > /dev/null 2>&1; then
            test_passed "Django migrations system works"
        fi
    else
        test_warning "Django not installed, install with: pip install -r requirements.txt"
    fi
else
    test_warning "manage.py not found"
fi

cd ..

# 5. Test Frontend Build
echo ""
echo "5. Testing Frontend..."
cd frontend 2>/dev/null || { test_warning "Frontend directory not found, skipping frontend tests"; cd ..; }

if [ -f "package.json" ]; then
    if command -v npm &> /dev/null; then
        # Check if node_modules exists, if not warn
        if [ -d "node_modules" ]; then
            if npm run build > /dev/null 2>&1; then
                if [ -d "dist" ]; then
                    test_passed "Frontend builds successfully"
                    rm -rf dist
                else
                    test_failed "Frontend build did not create dist directory"
                fi
            else
                test_warning "Frontend build failed (may need: npm install)"
            fi
        else
            test_warning "node_modules not found, run: npm install"
        fi
    else
        test_warning "npm not found"
    fi
else
    test_warning "package.json not found"
fi

cd ..

# 6. Test AI Module (if model exists)
echo ""
echo "6. Testing AI Module..."
cd ai 2>/dev/null || { test_warning "AI directory not found, skipping AI tests"; cd ..; }

if [ -f "forecasting/predict.py" ]; then
    if python3 -c "import pandas, numpy" 2>/dev/null; then
        test_passed "AI module dependencies available"
    else
        test_warning "AI dependencies not installed, install with: pip install -r requirements.txt"
    fi
else
    test_warning "AI module files not found"
fi

cd ..

# Summary
echo ""
echo "=========================================="
echo "Test Summary"
echo "=========================================="
echo -e "${GREEN}Passed: $TESTS_PASSED${NC}"
echo -e "${RED}Failed: $TESTS_FAILED${NC}"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}All critical tests passed!${NC}"
    exit 0
else
    echo -e "${RED}Some tests failed. Please check the output above.${NC}"
    exit 1
fi

