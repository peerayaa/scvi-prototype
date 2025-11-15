#!/bin/bash

# SCVI Prototype Quick Start Script

echo "========================================="
echo "SCVI Prototype - Quick Start"
echo "========================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is required but not installed."
    exit 1
fi

echo "✓ Python 3 found"

# Install dependencies
echo ""
echo "Installing dependencies..."
cd backend
pip3 install -r requirements.txt --quiet

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed"
else
    echo "✗ Failed to install dependencies"
    exit 1
fi

# Start server
echo ""
echo "========================================="
echo "Starting SCVI Prototype Server..."
echo "========================================="
echo ""
echo "Dashboard will open at: http://localhost:5000"
echo ""
echo "Demo Instructions:"
echo "  1. View current SCVI score and metrics"
echo "  2. Click 'Smart Recommendation Engine' tab"
echo "  3. Run the China vs. Mexico supplier comparison"
echo "  4. Try the 'Digital Twin Stress Test' tab"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""
echo "========================================="
echo ""

# Start Flask
python3 app.py
