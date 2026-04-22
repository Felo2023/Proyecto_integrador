#!/bin/bash

# Test script for ChatBot MLOps
# Usage: ./scripts/test.sh

set -e

echo "=========================================="
echo "Running Tests for ChatBot MLOps"
echo "=========================================="

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Run linting
echo ""
echo "Running linters..."
black --check . > /dev/null && echo "✓ Black" || echo "✗ Black failed"
isort --check-only . > /dev/null && echo "✓ isort" || echo "✗ isort failed"
flake8 src tests --max-line-length=100 > /dev/null && echo "✓ flake8" || echo "✗ flake8 failed"

# Run type checking
echo ""
echo "Running type checks..."
mypy src --ignore-missing-imports > /dev/null && echo "✓ mypy" || echo "✗ mypy failed"

# Run unit tests
echo ""
echo "Running unit tests..."
pytest tests/unit -v --tb=short --cov=src

# Run integration tests
echo ""
echo "Running integration tests..."
pytest tests/integration -v --tb=short

echo ""
echo "=========================================="
echo "✓ All tests passed!"
echo "=========================================="
