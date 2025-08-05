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

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to cleanup previous setup
cleanup() {
    print_header "🧹 Cleaning up previous setup..."
    
    # Stop and remove containers
    if command_exists docker-compose; then
        print_status "Stopping Docker containers..."
        docker-compose down --remove-orphans 2>/dev/null || true
        
        # Remove volumes if they exist
        print_status "Removing Docker volumes..."
        docker volume rm trino-test-platform_postgres_data 2>/dev/null || true
    fi
    
    # Kill any running Python processes on port 5000
    print_status "Checking for processes on port 5000..."
    PID=$(lsof -ti:5000 2>/dev/null || true)
    if [ ! -z "$PID" ]; then
        print_status "Stopping process on port 5000 (PID: $PID)..."
        kill -9 $PID 2>/dev/null || true
    fi
    
    print_status "Cleanup completed!"
    echo
}

# Function to check prerequisites
check_prerequisites() {
    print_header "🔍 Checking prerequisites..."
    
    local missing_deps=()
    
    # Check Docker
    if ! command_exists docker; then
        missing_deps+=("docker")
    fi
    
    # Check Docker Compose
    if ! command_exists docker-compose; then
        missing_deps+=("docker-compose")
    fi
    
    # Check Python
    if ! command_exists python3; then
        missing_deps+=("python3")
    fi
    
    # Check pip
    if ! command_exists pip3; then
        missing_deps+=("python3-pip")
    fi
    
    if [ ${#missing_deps[@]} -ne 0 ]; then
        print_error "Missing dependencies: ${missing_deps[*]}"
        echo
        print_status "To install missing dependencies on Ubuntu/WSL:"
        echo "sudo apt update"
        if [[ " ${missing_deps[*]} " =~ " docker " ]] || [[ " ${missing_deps[*]} " =~ " docker-compose " ]]; then
            echo "# Install Docker:"
            echo "curl -fsSL https://get.docker.com -o get-docker.sh"
            echo "sudo sh get-docker.sh"
            echo "sudo usermod -aG docker \$USER"
            echo "# Install Docker Compose:"
            echo "sudo apt install docker-compose-plugin"
        fi
        if [[ " ${missing_deps[*]} " =~ " python3 " ]] || [[ " ${missing_deps[*]} " =~ " python3-pip " ]]; then
            echo "sudo apt install python3 python3-pip python3-venv -y"
        fi
        echo
        print_error "Please install missing dependencies and re-run this script."
        exit 1
    fi
    
    print_status "All prerequisites are installed!"
    echo
}

# Function to setup Python environment
setup_python() {
    print_header "🐍 Setting up Python environment..."
    
    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        print_status "Creating Python virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    print_status "Activating virtual environment..."
    source venv/bin/activate
    
    # Upgrade pip
    print_status "Upgrading pip..."
    pip install --upgrade pip
    
    # Install required packages
    print_status "Installing Python packages..."
    pip install flask flask-cors trino python-dotenv
    
    print_status "Python environment setup completed!"
    echo
}

# Function to verify file structure
verify_files() {
    print_header "📁 Verifying file structure..."
    
    local required_files=(
        "docker-compose.yml"
        "trino-config/config.properties"
        "trino-config/node.properties"
        "trino-config/jvm.config"
        "trino-config/catalog/postgresql.properties"
        "trino-config/catalog/snowflake.properties"
        "init-data/01-create-tables.sql"
        "frontend/index.html"
        "trino_api.py"
    )
    
    local missing_files=()
    
    for file in "${required_files[@]}"; do
        if [ ! -f "$file" ]; then
            missing_files+=("$file")
        fi
    done
    
    if [ ${#missing_files[@]} -ne 0 ]; then
        print_error "Missing required files:"
        printf '%s\n' "${missing_files[@]}"
        echo
        print_warning "Please create the missing files according to the setup guide."
        read -p "Continue anyway? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    else
        print_status "All required files are present!"
    fi
    echo
}

# Function to start Docker services
start_docker() {
    print_header "🐳 Starting Docker services..."
    
    # Check if Docker daemon is running
    if ! docker info >/dev/null 2>&1; then
        print_error "Docker daemon is not running!"
        print_status "Try: sudo systemctl start docker"
        print_status "Or: sudo service docker start"
        exit 1
    fi
    
    # Build and start services
    print_status "Starting containers..."
    docker-compose up -d --build
    
    # Wait for services to be ready
    print_status "Waiting for services to start..."
    
    # Wait for PostgreSQL
    print_status "Waiting for PostgreSQL..."
    for i in {1..30}; do
        if docker exec local-postgres pg_isready -U postgres >/dev/null 2>&1; then
            print_status "PostgreSQL is ready!"
            break
        fi
        sleep 2
        if [ $i -eq 30 ]; then
            print_error "PostgreSQL failed to start within 60 seconds"
            docker-compose logs postgres
            exit 1
        fi
    done
    
    # Wait for Trino
    print_status "Waiting for Trino..."
    for i in {1..30}; do
        if curl -s http://localhost:8080/v1/info >/dev/null 2>&1; then
            print_status "Trino is ready!"
            break
        fi
        sleep 2
        if [ $i -eq 30 ]; then
            print_error "Trino failed to start within 60 seconds"
            docker-compose logs trino
            exit 1
        fi
    done
    
    print_status "Docker services are running!"
    echo
}

# Function to test connections
test_connections() {
    print_header "🔍 Testing connections..."
    
    # Test PostgreSQL
    print_status "Testing PostgreSQL connection..."
    if docker exec local-postgres psql -U postgres -d testdb -c "SELECT COUNT(*) FROM sales;" >/dev/null 2>&1; then
        print_status "✅ PostgreSQL connection successful!"
    else
        print_warning "❌ PostgreSQL connection failed"
    fi
    
    # Test Trino
    print_status "Testing Trino connection..."
    if curl -s http://localhost:8080/v1/info | grep -q "starting\\|running" 2>/dev/null; then
        print_status "✅ Trino connection successful!"
    else
        print_warning "❌ Trino connection failed"
    fi
    
    echo
}

# Function to show final status
show_status() {
    print_header "🎉 Setup Summary"
    
    echo "📊 Service Status:"
    echo "  • PostgreSQL: http://localhost:5432 (postgres/password)"
    echo "  • Trino Web UI: http://localhost:8080"
    echo "  • Frontend: http://localhost:3000"
    echo "  • API Backend: http://localhost:5000 (not started yet)"
    echo
    
    echo "🔧 Next Steps:"
    echo "  1. Update Snowflake credentials:"
    echo "     Edit: trino-config/catalog/snowflake.properties"
    echo
    echo "  2. Start the API backend:"
    echo "     source venv/bin/activate"
    echo "     python trino_api.py"
    echo
    echo "  3. Open the web interface:"
    echo "     http://localhost:3000"
    echo
    
    echo "🛠️  Useful Commands:"
    echo "  • View logs: docker-compose logs -f [service-name]"
    echo "  • Restart services: docker-compose restart"
    echo "  • Stop everything: docker-compose down"
    echo "  • Access Trino CLI: docker exec -it trino-cli trino"
    echo "  • Access PostgreSQL: docker exec -it local-postgres psql -U postgres -d testdb"
    echo
}

# Main execution
main() {
    print_header "🚀 Trino Multi-Database Platform Setup"
    echo
    
    # Parse command line arguments
    case "${1:-}" in
        "clean"|"cleanup")
            cleanup
            exit 0
            ;;
        "check")
            check_prerequisites
            exit 0
            ;;
        "--help"|"-h")
            echo "Usage: $0 [clean|check|--help]"
            echo "  clean    - Clean up previous setup"
            echo "  check    - Check prerequisites only"
            echo "  --help   - Show this help"
            exit 0
            ;;
    esac
    
    # Ask for cleanup if containers are running
    if docker ps | grep -q "trino\|local-postgres" 2>/dev/null; then
        print_warning "Found running containers from previous setup."
        read -p "Clean up and restart? (Y/n): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Nn]$ ]]; then
            cleanup
        fi
    fi
    
    # Run setup steps
    check_prerequisites
    verify_files
    setup_python
    start_docker
    test_connections
    show_status
    
    print_status "🎯 Setup completed successfully!"
}

# Run main function
main "$@"
