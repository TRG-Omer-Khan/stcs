# Technical Context: Trino + Cube.js + NL Service Platform

## Technology Stack

### Core Infrastructure
- **Database**: PostgreSQL 13
- **Query Engine**: Trino (latest)
- **Analytics**: Cube.js (latest)
- **API Framework**: Flask (Python)
- **Frontend**: Nginx + HTML/JS

### Data Platform Services
- **Semantic Layer**: Cube.js with YAML models
- **REST API**: Custom Trino API service
- **Web Interface**: React-based frontend


### AI/Natural Language Services
- **NL Processing**: Google Gemini AI
- **API Framework**: Flask (Python)
- **Chat Interface**: Nginx + HTML/JS

### Development & Operations
- **Containerization**: Docker & Docker Compose
- **Service Discovery**: Docker internal networking
- **Health Monitoring**: Built-in health checks
- **Configuration**: Environment variables

## Service Architecture

### Core Services (Always Running)
- **PostgreSQL**: Shared database (port 5432)
- **Trino**: Query federation engine (port 8080)

### Data Platform Services
- **Cube.js**: Analytics platform (ports 4000, 3001, 15432)
- **Trino API**: REST API service (port 5001)
- **Trino Frontend**: Web interface (port 3000)
- **DBT**: Data transformation container

### AI Services
- **NL Service**: Natural language processing (port 6001)
- **Chat UI**: Interactive chat interface (port 7001)

### Development Tools
- **Trino CLI**: Debugging and testing container

## Database Configuration

### PostgreSQL Setup
- **Main Database**: `testdb` (owned by testdb_user)
- **Sample Data**: customers and sales tables
- **User Credentials**: 
  - `testdb_user` / `testdb_password`
- **Schema**: `public` (default)

### Trino Catalogs
- **PostgreSQL**: Direct connection to PostgreSQL
- **Configuration**: `trino-config/catalog/postgresql.properties`

## API Endpoints

### Trino API
- `POST /api/query`: Execute SQL queries
- `GET /api/health`: Health check
- `POST /api/test-connection/snowflake`: Test connections

### NL Service
- `POST /api/nl/execute`: Execute natural language queries
- `GET /api/nl/health`: Health check
- `GET /api/nl/semantic-model`: Get available data models

### Cube.js API
- `POST /cubejs-api/v1/load`: Execute cube queries
- `GET /cubejs-api/v1/meta`: Get available cubes and measures

## Service Management

### Docker Compose Commands
```bash
# Start all services
docker compose up -d

# Start specific services
docker compose up -d postgresql trino
docker compose up -d cube trino-api trino-frontend
docker compose up -d nl-service chat-ui

# Check status
docker compose ps

# View logs
docker compose logs [service]
```

### Health Checks
All services implement health checks:
- **PostgreSQL**: `pg_isready -U postgres`
- **Trino**: `curl -f http://localhost:8080/v1/info`
- **Cube.js**: Built-in health checks
- **NL Service**: Custom health endpoint

## Development Workflow

### Local Development
1. **Start Core Services**: `docker compose up -d postgresql trino`
2. **Start Data Platform**: `docker compose up -d cube trino-api`
3. **Start AI Services**: `docker compose up -d nl-service chat-ui`
4. **Test Endpoints**: Use provided API endpoints
5. **Debug**: Check logs with `docker compose logs [service]`

### Configuration Management
- **Environment Variables**: Set in docker-compose.yml
- **External Config**: `nl-service/.env` (not in Git)
- **Cube Models**: YAML files in `model/cubes/`
- **Trino Config**: Properties files in `trino-config/`

## Security Considerations

### Container Security
- **Non-root users**: Services run as non-root where possible
- **Network isolation**: Services communicate through internal network
- **Port exposure**: Only necessary ports exposed to host

### API Security
- **Input validation**: All API inputs validated
- **Error sanitization**: Errors don't expose sensitive information
- **CORS configuration**: Web frontend can access APIs

## Monitoring & Logging

### Health Monitoring
```yaml
healthcheck:
  test: ["CMD-SHELL", "health check command"]
  interval: 30s
  timeout: 10s
  retries: 3
```

### Logging Pattern
- **Structured logging**: JSON format logs
- **Log levels**: DEBUG, INFO, WARNING, ERROR
- **Service logs**: Available via `docker compose logs`

## Future Enhancements

### Scalability
- **Horizontal scaling**: Multiple instances of stateless services
- **Load balancing**: Distribute load across instances
- **Database clustering**: PostgreSQL clustering for high availability

### Cloud Deployment
- **Container orchestration**: Kubernetes or ECS
- **Service mesh**: Istio for advanced networking
- **Monitoring**: Prometheus + Grafana
- **Logging**: ELK stack or similar

### BI Tool Integration
- **Cube.js SQL API**: Direct SQL access for BI tools
- **OAuth authentication**: Secure access for external tools
- **Data refresh**: Automated data pipeline updates 