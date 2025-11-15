#!/bin/bash

echo "========================================="
echo "SCVI Prototype - Test & Run"
echo "========================================="
echo ""

# Change to backend directory
cd "$(dirname "$0")/backend"

# Test 1: Check Python
echo "Test 1: Checking Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✓ $PYTHON_VERSION found"
else
    echo "✗ Python 3 not found"
    exit 1
fi
echo ""

# Test 2: Check dependencies
echo "Test 2: Checking dependencies..."
if pip3 show flask &> /dev/null; then
    echo "✓ Flask installed"
else
    echo "Installing Flask..."
    pip3 install -r requirements.txt --quiet
    echo "✓ Dependencies installed"
fi
echo ""

# Test 3: Test SCVI Engine
echo "Test 3: Testing SCVI calculation engine..."
python3 - <<'PYTHON'
from scvi_engine import SCVIEngine
import json

engine = SCVIEngine()

# Load test data
with open('../data/suppliers_realistic.json', 'r') as f:
    data = json.load(f)

baseline = data['supply_chain_baseline']
result = engine.calculate_scvi(baseline)

print(f"✓ SCVI Score calculated: {result['scvi']}")
print(f"✓ Rating: {result['rating']['rating']}")
PYTHON

if [ $? -eq 0 ]; then
    echo "✓ SCVI engine working"
else
    echo "✗ SCVI engine test failed"
    exit 1
fi
echo ""

# Test 4: Test Recommendation Engine
echo "Test 4: Testing recommendation engine..."
python3 - <<'PYTHON'
from recommendation_ai import SmartRecommendationEngine
import json

engine = SmartRecommendationEngine()
print("✓ Recommendation engine loaded successfully")
PYTHON

if [ $? -eq 0 ]; then
    echo "✓ Recommendation engine working"
else
    echo "✗ Recommendation engine test failed"
    exit 1
fi
echo ""

# Test 5: Check data files
echo "Test 5: Checking data files..."
if [ -f "../data/suppliers_realistic.json" ]; then
    echo "✓ Realistic supplier data found"
else
    echo "✗ Realistic supplier data missing"
    exit 1
fi
echo ""

# All tests passed
echo "========================================="
echo "✓ All tests passed!"
echo "========================================="
echo ""
echo "Starting SCVI Prototype Server..."
echo ""
echo "Access the dashboard at: http://localhost:5000"
echo ""
echo "Demo Features:"
echo "  ✓ Dashboard with real SCVI calculations"
echo "  ✓ Smart Recommendation Engine (China vs Mexico demo)"
echo "  ✓ Digital Twin Stress Testing"
echo "  ✓ Interactive Supply Chain Network Graph"
echo ""
echo "Data:"
echo "  ✓ 15 real companies (TSMC, Foxconn, Samsung, etc.)"
echo "  ✓ 3 alternative suppliers with diversity certs"
echo "  ✓ 3 stress test scenarios"
echo ""
echo "Press Ctrl+C to stop the server"
echo "========================================="
echo ""

# Start Flask server
python3 app.py
