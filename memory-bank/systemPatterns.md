# System Patterns: Trino Test Platform

## Architecture Overview

### Unified Platform Architecture
The platform uses a **single Docker Compose setup** with **service profiles** for dynamic management:

```
┌─────────────────────────────────────────────────────────────┐
│                    Unified Platform                        │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐ │
│  │   Core Services │  │ Data Platform   │  │ Orchestration│ │
│  │   (Always On)   │  │   Services      │  │   Services   │ │
│  └─────────────────┘  └─────────────────┘  └─────────────┘ │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐ │
│  │  AI Services    │  │ OpenMetadata    │  │ Management  │ │
│  │                 │  │   Services      │  │   Scripts    │ │
│  └─────────────────┘  └─────────────────┘  └─────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### Service Profile Strategy
- **Core Profile**: PostgreSQL, Elasticsearch, Trino (always running)
- **Data Platform Profile**: Cube.js, Trino API, Frontend, DBT
- **OpenMetadata Profile**: Server, Ingestion, Migration
- **Orchestration Profile**: Airflow Web Server, Scheduler
- **AI Services Profile**: NL Service, Chat UI

## Data Flow Patterns

### Multi-Source Federation Pattern
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│ PostgreSQL  │    │  Snowflake  │    │   Trino     │
│   (Local)   │───▶│   (Cloud)   │───▶│ Federation  │
└─────────────┘    └─────────────┘    └─────────────┘
                                              │
                                              ▼
                                    ┌─────────────┐
                                    │  Cube.js    │
                                    │ Semantic    │
                                    │   Layer     │
                                    └─────────────┘
                                              │
                                              ▼
                                    ┌─────────────┐
                                    │   APIs      │
                                    │  & UIs      │
                                    └─────────────┘
```

### API-First Pattern
All data access goes through standardized REST APIs:
- **Trino API**: Direct query access
- **Cube.js API**: Semantic layer access
- **NL Service API**: Natural language processing

## Container Orchestration Patterns

### Service Dependency Pattern
```yaml
services:
  postgresql:
    healthcheck: pg_isready
    networks: [app_net]
  
  elasticsearch:
    healthcheck: curl health endpoint
    networks: [app_net]
  
  trino:
    depends_on:
      postgresql:
        condition: service_healthy
    networks: [app_net]
```

### Health Check Pattern
All services implement health checks:
- **PostgreSQL**: `pg_isready -U postgres`
- **Elasticsearch**: `curl -s health endpoint`
- **Trino**: `curl -f http://localhost:8080/v1/info`
- **OpenMetadata**: `wget -q --spider healthcheck endpoint`

### Network Isolation Pattern
- **Shared Network**: `app_net` for all services
- **Service Discovery**: Container names as hostnames
- **Port Mapping**: External access through host ports

## Management Patterns

### Unified Management Script Pattern
```bash
# manage.sh - Single script for all operations
./manage.sh start core          # Start core services
./manage.sh start data-platform # Start data platform
./manage.sh start all           # Start all services
./manage.sh stop all            # Stop all services
```

### Service Profile Pattern
```yaml
# docker-compose.yml
services:
  postgresql:
    profiles: []  # Always running
  
  cube:
    profiles: ["data-platform"]  # Profile-specific
  
  airflow:
    profiles: ["orchestration"]  # Profile-specific
```

## Data Layer Patterns

### Semantic Layer Pattern
Cube.js provides business-friendly data models:
```javascript
// Cube.js model structure
cubes: {
  sales: { /* PostgreSQL sales data */ },
  customers: { /* PostgreSQL customers data */ },
  snowflake_sales: { /* Snowflake sales data */ },
  snowflake_customers: { /* Snowflake customers data */ },
  sales_comparison: { /* Cross-source comparison */ },
  customers_comparison: { /* Cross-source comparison */ }
}
```

### Federation Pattern
Trino connects multiple data sources:
```sql
-- Cross-source queries
SELECT * FROM postgresql.public.sales 
UNION ALL 
SELECT * FROM snowflake.public.sales
```

## API Patterns

### RESTful API Pattern
All APIs follow REST conventions:
- **GET /api/query**: Execute queries
- **GET /api/cubes**: List available cubes
- **POST /api/nl**: Natural language processing

### Error Handling Pattern
```python
# Consistent error responses
{
  "error": "Error message",
  "details": "Technical details",
  "status": 400
}
```

## UI Patterns

### Multi-Interface Pattern
- **Web Frontend**: React-based dashboard
- **Chat Interface**: AI-powered NL interface
- **Cube.js Playground**: Interactive query builder
- **OpenMetadata UI**: Metadata management
- **Airflow UI**: Workflow orchestration

### CORS Configuration Pattern
```javascript
// Enable cross-origin requests
app.use(cors({
  origin: ['http://localhost:3000', 'http://localhost:7000'],
  credentials: true
}));
```

## Security Patterns

### Container Security Pattern
- **Non-root users**: Services run as non-root where possible
- **Network isolation**: Services communicate through internal network
- **Port exposure**: Only necessary ports exposed to host

### API Security Pattern
- **Input validation**: All API inputs validated
- **Error sanitization**: Errors don't expose sensitive information
- **Rate limiting**: API rate limiting (future enhancement)

## Monitoring Patterns

### Health Check Pattern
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
- **Log aggregation**: Centralized logging (future enhancement)

## Deployment Patterns

### Docker Compose Pattern
```yaml
# Single compose file with profiles
version: '3.8'
services:
  # Core services (always running)
  postgresql: { ... }
  elasticsearch: { ... }
  trino: { ... }
  
  # Profile-specific services
  cube:
    profiles: ["data-platform"]
  airflow:
    profiles: ["orchestration"]
```

### Environment Configuration Pattern
```bash
# Environment variables for configuration
DB_HOST=postgresql
DB_PORT=5432
DB_USER=user
DB_PASSWORD=password
```

## Development Patterns

### Service Development Pattern
1. **Define service** in docker-compose.yml
2. **Add health check** for monitoring
3. **Configure dependencies** for proper startup order
4. **Add to appropriate profile** for dynamic management
5. **Update manage.sh** if needed

### Testing Pattern
- **Unit tests**: Individual service testing
- **Integration tests**: Cross-service testing
- **End-to-end tests**: Full workflow testing
- **Health checks**: Automated service validation

## Future Enhancement Patterns

### Scalability Pattern
- **Horizontal scaling**: Multiple instances of stateless services
- **Load balancing**: Distribute load across instances
- **Database clustering**: PostgreSQL clustering for high availability

### Cloud Deployment Pattern
- **Container orchestration**: Kubernetes or ECS
- **Service mesh**: Istio for advanced networking
- **Monitoring**: Prometheus + Grafana
- **Logging**: ELK stack or similar

### BI Tool Integration Pattern
- **Cube.js SQL API**: Direct SQL access for BI tools
- **OAuth authentication**: Secure access for external tools
- **Data refresh**: Automated data pipeline updates 