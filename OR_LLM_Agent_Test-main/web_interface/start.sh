#!/bin/bash
# Startup script for OR LLM Agent Web Interface

echo "🚀 Starting OR LLM Agent Web Interface..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from template..."
    cp .env.example .env
    echo "📝 Please edit .env file with your API keys and run this script again."
    exit 1
fi

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if docker-compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Parse command line arguments
ACTION=${1:-up}

case $ACTION in
    up)
        echo "🔨 Building and starting services..."
        docker-compose up --build -d
        echo "✅ Services started successfully!"
        echo "🌐 Access the interface at: http://localhost:8000"
        echo "📊 View logs with: ./start.sh logs"
        ;;
    down)
        echo "🛑 Stopping services..."
        docker-compose down
        echo "✅ Services stopped successfully!"
        ;;
    restart)
        echo "🔄 Restarting services..."
        docker-compose down
        docker-compose up --build -d
        echo "✅ Services restarted successfully!"
        ;;
    logs)
        echo "📋 Viewing logs (Ctrl+C to exit)..."
        docker-compose logs -f
        ;;
    status)
        echo "📊 Service status:"
        docker-compose ps
        ;;
    clean)
        echo "🧹 Cleaning up Docker resources..."
        docker-compose down -v
        docker system prune -f
        echo "✅ Cleanup complete!"
        ;;
    dev)
        echo "🛠️  Starting in development mode..."
        pip install -r requirements.txt
        python app.py
        ;;
    *)
        echo "Usage: ./start.sh [up|down|restart|logs|status|clean|dev]"
        echo ""
        echo "Commands:"
        echo "  up       - Build and start services (default)"
        echo "  down     - Stop services"
        echo "  restart  - Restart services"
        echo "  logs     - View service logs"
        echo "  status   - Show service status"
        echo "  clean    - Clean up Docker resources"
        echo "  dev      - Run in local development mode"
        exit 1
        ;;
esac
