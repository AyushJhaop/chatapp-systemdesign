#!/bin/bash

# ChatFlow Quick Start Script
# This script starts all services using Docker Compose

echo "🚀 Starting ChatFlow..."
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚙️  Creating .env file from .env.example..."
    cp .env.example .env
    echo "✅ .env file created"
    echo "⚠️  Please update SECRET_KEY in .env for production use!"
    echo ""
fi

# Create upload directory if it doesn't exist
if [ ! -d "data/uploads" ]; then
    echo "📁 Creating uploads directory..."
    mkdir -p data/uploads
    echo "✅ Uploads directory created"
    echo ""
fi

# Stop any running containers
echo "🛑 Stopping existing containers..."
docker-compose down

# Build and start services
echo ""
echo "🔨 Building and starting services..."
echo "This may take a few minutes on first run..."
echo ""

docker-compose up --build -d

# Wait for services to be ready
echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check service health
echo ""
echo "🔍 Checking service health..."
echo ""

# Check if MongoDB is running
if docker-compose ps | grep -q "mongodb.*Up"; then
    echo "✅ MongoDB is running"
else
    echo "❌ MongoDB failed to start"
fi

# Check if Redis is running
if docker-compose ps | grep -q "redis.*Up"; then
    echo "✅ Redis is running"
else
    echo "❌ Redis failed to start"
fi

# Check if RabbitMQ is running
if docker-compose ps | grep -q "rabbitmq.*Up"; then
    echo "✅ RabbitMQ is running"
else
    echo "❌ RabbitMQ failed to start"
fi

# Check if App is running
if docker-compose ps | grep -q "app.*Up"; then
    echo "✅ FastAPI app is running"
else
    echo "❌ FastAPI app failed to start"
fi

# Check if Nginx is running
if docker-compose ps | grep -q "nginx.*Up"; then
    echo "✅ Nginx is running"
else
    echo "❌ Nginx failed to start"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🎉 ChatFlow is ready!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📍 Access Points:"
echo "   API:              http://localhost"
echo "   Swagger UI:       http://localhost/docs"
echo "   ReDoc:            http://localhost/redoc"
echo "   Health Check:     http://localhost/health"
echo "   RabbitMQ UI:      http://localhost:15672 (guest/guest)"
echo ""
echo "🔧 Useful Commands:"
echo "   View logs:        docker-compose logs -f"
echo "   Stop services:    docker-compose down"
echo "   Restart:          docker-compose restart"
echo "   Clean restart:    docker-compose down -v && docker-compose up --build"
echo ""
echo "📚 Documentation:"
echo "   README:           ./README.md"
echo "   API Guide:        ./docs/API_GUIDE.md"
echo "   Architecture:     ./docs/ARCHITECTURE.md"
echo "   Viva Guide:       ./docs/VIVA_GUIDE.md"
echo ""
echo "💡 Quick Test:"
echo "   1. Open http://localhost/docs in your browser"
echo "   2. Try the /auth/register endpoint"
echo "   3. Use the token to test other endpoints"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
