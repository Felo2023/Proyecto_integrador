#!/bin/bash

# Setup script for initial project configuration
# Usage: ./scripts/setup.sh

set -e

echo "=========================================="
echo "Setting up ChatBot MLOps Project"
echo "=========================================="

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $PYTHON_VERSION"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate
echo "✓ Virtual environment activated"

# Upgrade pip
pip install --upgrade pip setuptools wheel > /dev/null

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Setup pre-commit hooks
echo "Setting up pre-commit hooks..."
pre-commit install

# Create .env file
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "! Please edit .env with your configuration"
fi

# Create credentials directory
mkdir -p credentials
echo "! Please add your GCP service account key to credentials/service-account-key.json"

# Create data directories
mkdir -p data/raw data/processed
touch data/raw/.gitkeep data/processed/.gitkeep

# Create models directories
mkdir -p models/checkpoints models/artifacts
touch models/checkpoints/.gitkeep models/artifacts/.gitkeep

# Create logs directory
mkdir -p logs
touch logs/.gitkeep

echo ""
echo "=========================================="
echo "✓ Setup complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env with your configuration"
echo "2. Add your GCP service account key"
echo "3. Run: docker-compose up -d"
echo "4. Run: python -m src.app.main"
echo ""
