#!/bin/bash

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}$1${NC}"
}

# Function to show usage
show_usage() {
    echo "Usage: $0 [COMMAND] [PROFILE]"
    echo ""
    echo "Commands:"
    echo "  start [profile]    - Start services with optional profile"
    echo "  stop [profile]     - Stop services with optional profile"
    echo "  restart [profile]  - Restart services with optional profile"
    echo "  logs [service]     - Show logs for specific service"
    echo "  status            - Show status of all services"
    echo "  clean             - Stop and remove all containers/volumes"
    echo "  help              - Show this help message"
    echo ""
    echo "Profiles:"
    echo "  core              - Core infrastructure (postgresql, elasticsearch, trino)"
    echo "  data-platform     - Data platform services (cube, trino-api, frontend, dbt)"
    echo "  openmetadata      - OpenMetadata services"
    echo "  ai-services       - AI/NL services (nl-service, chat-ui)"
    echo "  orchestration     - Orchestration services (airflow)"
    echo "  all               - All services with all profiles (data-platform, openmetadata, ai-services, orchestration)"
    echo ""
    echo "Examples:"
    echo "  $0 start                    # Start all services"
    echo "  $0 start core              # Start only core services"
    echo "  $0 start data-platform     # Start data platform services"
    echo "  $0 logs trino              # Show Trino logs"
    echo "  $0 status                  # Show all service status"
}

# Function to start services
start_services() {
    local profile=$1
    print_header "🚀 Starting services..."
    
    if [ -n "$profile" ] && [ "$profile" != "all" ]; then
        print_status "Starting services with profile: $profile"
        docker compose --profile "$profile" up -d --remove-orphans
    else
        print_status "Starting all services with all profiles"
        docker compose --profile "data-platform" --profile "openmetadata" --profile "ai-services" --profile "orchestration" up -d --remove-orphans
    fi
    
    print_status "Services started successfully!"
    echo ""
    show_service_urls "$profile"
}

# Function to stop services
stop_services() {
    local profile=$1
    print_header "🛑 Stopping services..."
    
    if [ -n "$profile" ] && [ "$profile" != "all" ]; then
        print_status "Stopping services with profile: $profile"
        docker compose --profile "$profile" down --remove-orphans
    else
        print_status "Stopping all services with all profiles"
        docker compose --profile "data-platform" --profile "openmetadata" --profile "ai-services" --profile "orchestration" down --remove-orphans
    fi
    
    print_status "Services stopped successfully!"
}

# Function to restart services
restart_services() {
    local profile=$1
    print_header "🔄 Restarting services..."
    
    stop_services "$profile"
    sleep 2
    start_services "$profile"
}

# Function to show logs
show_logs() {
    local service=$1
    if [ -n "$service" ]; then
        print_status "Showing logs for $service..."
        docker compose logs -f "$service"
    else
        print_status "Showing logs for all services..."
        docker compose logs -f
    fi
}

# Function to show service status
show_status() {
    print_header "📊 Service Status"
    docker compose ps
    echo ""
    show_service_urls
}

# Function to show service URLs
show_service_urls() {
    local profile=$1
    print_header "🌐 Service URLs"
    
    echo "Core Services:"
    echo "  • PostgreSQL: localhost:5432 (postgres/password)"
    echo "  • Elasticsearch: http://localhost:9200"
    echo "  • Trino: http://localhost:8080"
    echo ""
    
    if [ -z "$profile" ] || [ "$profile" = "all" ] || [ "$profile" = "data-platform" ]; then
        echo "Data Platform Services:"
        echo "  • Trino Frontend: http://localhost:3000"
        echo "  • Trino API: http://localhost:5000"
        echo "  • Cube.js API: http://localhost:4000"
        echo "  • Cube.js Dashboard: http://localhost:3001"
        echo ""
    fi
    
    if [ -z "$profile" ] || [ "$profile" = "all" ] || [ "$profile" = "openmetadata" ]; then
        echo "OpenMetadata Services:"
        echo "  • OpenMetadata Server: http://localhost:8585"
        echo "  • OpenMetadata Admin: http://localhost:8586"
        echo "  • Ingestion Service: http://localhost:8080"
        echo ""
    fi
    
    if [ -z "$profile" ] || [ "$profile" = "all" ] || [ "$profile" = "ai-services" ]; then
        echo "AI Services:"
        echo "  • NL Service: http://localhost:6001"
        echo "  • Chat UI: http://localhost:7000"
        echo ""
    fi
    
    if [ -z "$profile" ] || [ "$profile" = "all" ] || [ "$profile" = "orchestration" ]; then
        echo "Orchestration Services:"
        echo "  • Airflow: http://localhost:8081 (admin/admin)"
        echo ""
    fi
}

# Function to clean up
clean_up() {
    print_header "🧹 Cleaning up..."
    print_warning "This will stop and remove all containers, networks, and volumes!"
    read -p "Are you sure? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_status "Stopping and removing all containers..."
        docker compose down -v --remove-orphans
        print_status "Removing all volumes..."
        docker volume prune -f
        print_status "Cleanup completed!"
    else
        print_status "Cleanup cancelled."
    fi
}

# Main script logic
case "${1:-help}" in
    "start")
        start_services "${2:-all}"
        ;;
    "stop")
        stop_services "${2:-all}"
        ;;
    "restart")
        restart_services "${2:-all}"
        ;;
    "logs")
        show_logs "$2"
        ;;
    "status")
        show_status
        ;;
    "clean")
        clean_up
        ;;
    "help"|*)
        show_usage
        ;;
esac 