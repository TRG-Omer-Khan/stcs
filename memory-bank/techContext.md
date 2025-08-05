# Tech Context: Trino Test Platform

## Technology Stack

### Core Infrastructure
- **Containerization**: Docker Compose v2 with unified setup
- **Service Management**: Custom `manage.sh` script with service profiles
- **Networking**: Docker networks with service discovery
- **Health Monitoring**: Built-in health checks for all services

### Data Layer
- **Federation Engine**: Trino (PrestoSQL) for multi-source queries
- **Primary Database**: PostgreSQL 13 with proper initialization
- **Cloud Database**: Snowflake for external data
- **Search Engine**: Elasticsearch 8.11.4 for metadata
- **Semantic Layer**: Cube.js for business-friendly data models

### Orchestration & Metadata
- **Metadata Management**: OpenMetadata 1.8.1
- **Workflow Orchestration**: Apache Airflow
- **Data Ingestion**: OpenMetadata Ingestion Service
- **Data Transformation**: DBT (Data Build Tool)

### APIs & Services
- **Trino API**: Flask-based REST API for direct queries
- **NL Service**: Python service with Google Gemini AI
- **Cube.js API**: Semantic layer REST API
- **Cube.js SQL API**: Direct SQL access (port 15432)

### Frontend & Interfaces
- **Web Frontend**: React-based dashboard (port 3000)
- **Chat UI**: AI-powered natural language interface (port 7000)
- **Cube.js Playground**: Interactive query builder (port 4000)
- **OpenMetadata UI**: Metadata management (port 8585)
- **Airflow UI**: Workflow orchestration (port 8081)

### AI & Analytics
- **Natural Language Processing**: Google Gemini API
- **Analytics Platform**: Cube.js with 6 semantic cubes
- **Query Federation**: Cross-source data queries
- **Multi-Cube Queries**: Automatic joins and relationships

## Development Environment

### Prerequisites
- **Docker**: Version 20.10+ with Docker Compose v2
- **Git**: For version control
- **Bash**: For management scripts
- **Ports**: Various ports for different services (see port mapping)

### Local Setup
```bash
# Clone repository
git clone <repository-url>
cd trino_test_platform

# Start core services
./manage.sh start core

# Start additional services as needed
./manage.sh start data-platform
./manage.sh start openmetadata
./manage.sh start orchestration
./manage.sh start ai-services
```

### Service Profiles
- **Core**: PostgreSQL, Elasticsearch, Trino (always running)
- **Data Platform**: Cube.js, Trino API, Frontend, DBT
- **OpenMetadata**: Server, Ingestion, Migration
- **Orchestration**: Airflow Web Server, Scheduler
- **AI Services**: NL Service, Chat UI

## Port Configuration

### Core Services
- **PostgreSQL**: 5432 (postgres/password)
- **Elasticsearch**: 9200, 9300
- **Trino**: 8080

### Data Platform Services
- **Trino Frontend**: 3000
- **Trino API**: 5000
- **Cube.js API**: 4000
- **Cube.js Dashboard**: 3001
- **Cube.js SQL API**: 15432

### Orchestration Services
- **OpenMetadata Server**: 8585
- **OpenMetadata Admin**: 8586
- **OpenMetadata Ingestion**: 8082
- **Airflow**: 8081 (admin/admin)

### AI Services
- **NL Service**: 6001
- **Chat UI**: 7000

## Database Configuration

### PostgreSQL Setup
- **Version**: 13
- **Initialization**: Custom init scripts for users and databases
- **Users Created**:
  - `openmetadata_user` / `openmetadata_password`
  - `airflow_user` / `airflow_pass`
- **Databases Created**:
  - `openmetadata_db` (owned by openmetadata_user)
  - `airflow_db` (owned by airflow_user)
- **Schema**: Mock sales and customers data

### Snowflake Configuration
- **Connection**: External cloud instance
- **Schema**: Mock sales and customers data
- **Federation**: Connected via Trino

## API Specifications

### Trino API
- **Base URL**: `http://localhost:5000`
- **Endpoints**:
  - `GET /api/query` - Execute SQL queries
  - `GET /api/health` - Health check
- **Authentication**: None (development)
- **CORS**: Enabled for web frontend

### NL Service API
- **Base URL**: `http://localhost:6001`
- **Endpoints**:
  - `POST /api/nl` - Natural language processing
- **AI Integration**: Google Gemini API
- **Response Format**: JSON with Cube.js queries

### Cube.js API
- **Base URL**: `http://localhost:4000`
- **Endpoints**:
  - `GET /cubejs-api/v1/load` - Query execution
  - `GET /cubejs-api/v1/meta` - Metadata
- **SQL API**: Available at port 15432

## Configuration Management

### Environment Variables
```bash
# Core Configuration
TRINO_HOST=trino-coordinator
TRINO_PORT=8080
TRINO_USER=admin

# Database Configuration
DB_HOST=postgresql
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=password

# AI Configuration
GEMINI_API_KEY=your-api-key

# Cube.js Configuration
CUBEJS_DEV_MODE=true
CUBEJS_API_SECRET=your-secret-key
CUBEJS_DB_TYPE=trino
```

### Docker Compose Configuration
- **Version**: 3.8 (with v2 compatibility)
- **Networks**: `app_net` for all services
- **Volumes**: Persistent data storage
- **Health Checks**: All services monitored
- **Service Dependencies**: Proper startup order

## Security Considerations

### Development Environment
- **No Authentication**: APIs open for development
- **CORS Enabled**: Web frontend access allowed
- **Container Isolation**: Services isolated in Docker network
- **Non-root Users**: Services run as non-root where possible

### Production Considerations
- **Authentication**: OAuth or API key authentication
- **HTTPS**: SSL/TLS encryption
- **Rate Limiting**: API rate limiting
- **Monitoring**: Comprehensive logging and monitoring

## Performance Characteristics

### Query Performance
- **Trino Federation**: Cross-source query optimization
- **Cube.js Caching**: Semantic layer caching
- **Connection Pooling**: Database connection management
- **Async Processing**: Non-blocking API calls

### Scalability
- **Horizontal Scaling**: Stateless services can be scaled
- **Load Balancing**: Multiple instances support
- **Database Clustering**: PostgreSQL clustering ready
- **Cloud Deployment**: Kubernetes/ECS ready

## Monitoring & Logging

### Health Checks
- **PostgreSQL**: `pg_isready -U postgres`
- **Elasticsearch**: `curl -s health endpoint`
- **Trino**: `curl -f http://localhost:8080/v1/info`
- **OpenMetadata**: `wget -q --spider healthcheck endpoint`

### Logging
- **Structured Logs**: JSON format for parsing
- **Log Levels**: DEBUG, INFO, WARNING, ERROR
- **Service Logs**: Individual service logging
- **Centralized Logging**: Future enhancement

## Deployment Options

### Local Development
- **Docker Compose**: Single command startup
- **Service Profiles**: Dynamic service management
- **Hot Reload**: Code changes without restart
- **Debug Mode**: Development-friendly configuration

### Cloud Deployment
- **Container Orchestration**: Kubernetes or ECS
- **Service Mesh**: Istio for advanced networking
- **Monitoring**: Prometheus + Grafana
- **Logging**: ELK stack or similar
- **CI/CD**: Automated deployment pipelines

## Integration Capabilities

### BI Tool Integration
- **Cube.js SQL API**: Direct SQL access for BI tools
- **REST APIs**: Standard REST endpoints
- **OAuth Support**: Authentication for external tools
- **Data Refresh**: Automated data pipeline updates

### External Systems
- **API Gateway**: Future enhancement
- **Message Queues**: For async processing
- **Event Streaming**: Real-time data processing
- **Data Lakes**: Integration with data lakes

## Troubleshooting

### Common Issues
1. **Service Startup**: Check health checks and dependencies
2. **Network Connectivity**: Verify Docker network configuration
3. **Database Connection**: Check PostgreSQL initialization
4. **API Access**: Verify CORS and port configuration

### Debug Commands
```bash
# Check service status
docker compose ps

# View service logs
docker logs <service-name>

# Test network connectivity
docker exec <container> ping <hostname>

# Check database connection
docker exec shared_postgresql psql -U postgres -c "\l"
```

## Future Enhancements

### Planned Features
- **Authentication**: User management and access control
- **Advanced Analytics**: Machine learning integration
- **Real-time Data**: Streaming data processing
- **Enhanced UI**: Improved user interfaces
- **BI Tool Integration**: Tableau, Power BI integration

### Technical Improvements
- **Performance Optimization**: Query and caching improvements
- **Security Hardening**: Production-ready security
- **Monitoring Enhancement**: Comprehensive observability
- **Documentation**: Complete user and API documentation 