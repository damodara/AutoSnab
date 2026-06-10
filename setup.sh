#!/bin/bash

echo "=========================================="
echo "AutoSnab Service Setup Script"
echo "=========================================="
echo ""

if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

echo "✓ Docker found"

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✓ Docker Compose found"

if [ ! -f .env ]; then
    echo ""
    echo "⚠️  .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "✓ .env file created"
    echo "  Please update .env with your actual configuration"
fi

echo ""
echo "=========================================="
echo "Starting Docker Compose services..."
echo "=========================================="
echo ""


docker-compose up -d

echo ""
echo "✓ Services are starting..."
echo ""
echo "Waiting for database to be ready..."
sleep 5


echo "Running database migrations..."
docker-compose exec -T app alembic upgrade head

echo ""
echo "=========================================="
echo "✓ Setup Complete!"
echo "=========================================="
echo ""
echo "Services running on:"
echo "  - Main API: http://localhost:8000"
echo "  - External Service: http://localhost:8001"
echo "  - API Docs: http://localhost:8000/docs"
echo ""
echo "View logs with: docker-compose logs -f"
echo "Stop services with: docker-compose down"
echo ""
