#!/bin/bash
# Pokebro startup script

set -e

echo "🌉 Pokebro - Unified Poke Bridge"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "✗ Configuration file '.env' not found."
    echo "  Please copy .env.example to .env and configure your settings."
    echo ""
    echo "  Run: cp .env.example .env"
    exit 1
fi

# Run Pokebro
echo "Starting Pokebro..."
echo ""
PYTHONPATH=. python3 -m src.main
