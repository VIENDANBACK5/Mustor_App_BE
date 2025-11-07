#!/bin/bash

echo "🐳 Docker Quick Start - Chatbot API"
echo "===================================="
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

echo "✅ Docker is installed"
echo "✅ Docker Compose is installed"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env file and add your API keys:"
    echo "   - OPENAI_API_KEY"
    echo "   - SPOTIFY_CLIENT_ID"
    echo "   - SPOTIFY_CLIENT_SECRET"
    echo ""
    echo "Do you want to edit .env now? (y/n)"
    read -r response
    if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        ${EDITOR:-nano} .env
    else
        echo ""
        echo "Please edit .env manually before starting:"
        echo "  nano .env"
        echo ""
        echo "Then run this script again."
        exit 1
    fi
fi

# Validate required environment variables
echo "🔍 Checking API keys in .env..."
source .env

if [ -z "$OPENAI_API_KEY" ] || [ "$OPENAI_API_KEY" == "your_openai_api_key_here" ]; then
    echo "❌ OPENAI_API_KEY is not configured in .env"
    exit 1
fi

if [ -z "$SPOTIFY_CLIENT_ID" ] || [ "$SPOTIFY_CLIENT_ID" == "your_spotify_client_id_here" ]; then
    echo "❌ SPOTIFY_CLIENT_ID is not configured in .env"
    exit 1
fi

if [ -z "$SPOTIFY_CLIENT_SECRET" ] || [ "$SPOTIFY_CLIENT_SECRET" == "your_spotify_client_secret_here" ]; then
    echo "❌ SPOTIFY_CLIENT_SECRET is not configured in .env"
    exit 1
fi

echo "✅ API keys configured"
echo ""

# Ask user for mode
echo "Select mode:"
echo "1) Development (with hot reload)"
echo "2) Production (4 workers, optimized)"
echo ""
read -p "Enter choice (1 or 2): " mode_choice

case $mode_choice in
    1)
        echo ""
        echo "🚀 Starting in DEVELOPMENT mode..."
        docker-compose build
        docker-compose up -d
        ;;
    2)
        echo ""
        echo "🚀 Starting in PRODUCTION mode..."
        docker-compose -f docker-compose.prod.yml build
        docker-compose -f docker-compose.prod.yml up -d
        ;;
    *)
        echo "Invalid choice. Exiting."
        exit 1
        ;;
esac

echo ""
echo "⏳ Waiting for service to be ready..."
sleep 5

# Check if service is running
if curl -s http://localhost:8000/api/health > /dev/null 2>&1; then
    echo ""
    echo "✅ Chatbot API is running successfully!"
    echo ""
    echo "📍 Access points:"
    echo "   API Documentation: http://localhost:8000/docs"
    echo "   ReDoc:            http://localhost:8000/re-docs"
    echo "   Health Check:     http://localhost:8000/api/health"
    echo ""
    echo "🎵 Demo UI: Open demo_chatbot.html in your browser"
    echo ""
    echo "📊 Useful commands:"
    echo "   View logs:      docker-compose logs -f chatbot"
    echo "   Stop service:   docker-compose down"
    echo "   Restart:        docker-compose restart"
    echo "   Or use:         make help"
    echo ""
else
    echo ""
    echo "⚠️  Service might still be starting..."
    echo "Check logs with: docker-compose logs -f chatbot"
    echo ""
fi
