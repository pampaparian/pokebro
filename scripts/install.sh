#!/bin/bash
# Pokebro installation script

set -e

echo "🌉 Pokebro - Installation"
echo ""

# Create virtual environment
echo "[1/3] Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "[2/3] Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env if not exists
echo "[3/3] Setting up configuration..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✓ Created .env file. Please edit it with your settings."
else
    echo "✓ .env file already exists."
fi

echo ""
echo "✓ Installation complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env with your configuration:"
echo "   nano .env"
echo ""
echo "2. Run Pokebro:"
echo "   bash scripts/start.sh"
echo ""
