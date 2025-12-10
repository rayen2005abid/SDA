#!/bin/bash

# Medical Appointment System - Docker Startup Script
# This script helps you quickly start the application in different modes

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored messages
print_message() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Check if Docker is installed
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    print_message "Docker and Docker Compose are installed ✓"
}

# Create .env file if it doesn't exist
setup_env() {
    if [ ! -f .env ]; then
        print_warning ".env file not found. Creating from .env.example..."
        cp .env.example .env
        print_message ".env file created. Please review and update if needed."
    else
        print_message ".env file exists ✓"
    fi
}

# Create data directory
setup_data_dir() {
    if [ ! -d ./data ]; then
        print_message "Creating data directory..."
        mkdir -p ./data
    fi
    print_message "Data directory ready ✓"
}

# Start in production mode
start_production() {
    print_message "Starting in PRODUCTION mode..."
    docker-compose down
    docker-compose build
    docker-compose up -d
    print_message "Services started!"
    print_message "Frontend: http://localhost"
    print_message "Backend API: http://localhost:5000"
    print_message ""
    print_message "View logs with: docker-compose logs -f"
}

# Start in development mode
start_development() {
    print_message "Starting in DEVELOPMENT mode..."
    docker-compose -f docker-compose.dev.yml down
    docker-compose -f docker-compose.dev.yml build
    docker-compose -f docker-compose.dev.yml up
}

# Stop all services
stop_services() {
    print_message "Stopping all services..."
    docker-compose down
    docker-compose -f docker-compose.dev.yml down
    print_message "All services stopped ✓"
}

# Show logs
show_logs() {
    docker-compose logs -f
}

# Show status
show_status() {
    print_message "Service Status:"
    docker-compose ps
    echo ""
    print_message "Health Status:"
    docker inspect --format='{{.Name}}: {{.State.Health.Status}}' medical-backend 2>/dev/null || echo "Backend: not running"
    docker inspect --format='{{.Name}}: {{.State.Health.Status}}' medical-frontend 2>/dev/null || echo "Frontend: not running"
}

# Clean everything
clean_all() {
    print_warning "This will remove all containers, volumes, and images. Are you sure? (y/N)"
    read -r response
    if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        print_message "Cleaning up..."
        docker-compose down -v
        docker-compose -f docker-compose.dev.yml down -v
        docker system prune -f
        print_message "Cleanup complete ✓"
    else
        print_message "Cleanup cancelled"
    fi
}

# Show help
show_help() {
    cat << EOF
Medical Appointment System - Docker Management Script

Usage: ./docker-start.sh [command]

Commands:
    prod        Start in production mode (default)
    dev         Start in development mode with hot-reload
    stop        Stop all services
    logs        Show logs from all services
    status      Show status of all services
    clean       Remove all containers, volumes, and images
    help        Show this help message

Examples:
    ./docker-start.sh prod      # Start production
    ./docker-start.sh dev       # Start development
    ./docker-start.sh logs      # View logs
    ./docker-start.sh status    # Check status

EOF
}

# Main script
main() {
    check_docker
    setup_env
    setup_data_dir
    
    case "${1:-prod}" in
        prod|production)
            start_production
            ;;
        dev|development)
            start_development
            ;;
        stop)
            stop_services
            ;;
        logs)
            show_logs
            ;;
        status)
            show_status
            ;;
        clean)
            clean_all
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            print_error "Unknown command: $1"
            show_help
            exit 1
            ;;
    esac
}

main "$@"
