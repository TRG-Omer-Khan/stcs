# System Patterns: Trino + Cube.js + NL Service Platform

## Architecture Overview

### Streamlined Platform Architecture
The platform uses a **single Docker Compose setup** with **focused services**:

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlined Platform                    │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐ │
│  │   Core Services │  │ Data Platform   │  │ AI Services │ │
│  │   (Always On)   │  │   Services      │  │             │ │
│  └─────────────────┘  └─────────────────┘  └─────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### Service Strategy
- **Core Services**: PostgreSQL, Trino (always running)
- **Data Platform Services**: Cube.js, Trino API, Frontend, DBT
- **AI Services**: NL Service, Chat UI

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
  
  trino:
    depends_on:
      postgresql:
        condition: service_healthy
    networks: [app_net]
```

### Health Check Pattern
All services implement health checks:
- **PostgreSQL**: `pg_isready -U postgres`
- **Trino**: `curl -f http://localhost:8080/v1/info`
- **Cube.js**: Built-in health checks
- **NL Service**: Custom health endpoint

### Network Isolation Pattern
- **Shared Network**: `app_net` for all services
- **Service Discovery**: Container names as hostnames
- **Port Mapping**: External access through host ports

## Management Patterns

### Docker Compose Pattern
```bash
# Direct Docker Compose commands
docker compose up -d postgresql trino          # Start core services
docker compose up -d cube trino-api            # Start data platform
docker compose up -d nl-service chat-ui        # Start AI services
docker compose up -d                           # Start all services
```

## Data Modeling Patterns

### Cube.js Semantic Layer Pattern
```yaml
# model/cubes/postgresql_sales.yml
cubes:
  - name: PostgreSQLSales
    sql: SELECT *, 'PostgreSQL' as source_database FROM postgresql.public.sales
    
    measures:
      - name: totalSales
        sql: "{total_amount}"
        type: sum
```

### NL Service Integration Pattern
```python
# nl-service/nl_api.py
def execute_nl_query(user_question):
    # 1. Generate Cube.js query from natural language
    cube_query = generate_cube_query(user_question)
    
    # 2. Execute query via Cube.js API
    response = requests.post(f"{CUBE_API_URL}/load", json={'query': cube_query})
    
    # 3. Return formatted results
    return format_response(response.json())
```

## Error Handling Patterns

### Graceful Degradation Pattern
- **Service Health Checks**: Monitor service availability
- **Connection Retries**: Automatic retry on connection failures
- **Fallback Responses**: Provide helpful error messages

### Logging Pattern
```python
# Comprehensive logging for debugging
logger.info(f"Processing question: {user_question}")
logger.info(f"Generated cube query: {cube_query}")
logger.info(f"Cube.js response: {response_data}")
```

## Configuration Patterns

### Environment-Based Configuration
```yaml
# docker-compose.yml
environment:
  - CUBEJS_DB_TYPE=trino
  - CUBEJS_DB_HOST=trino-coordinator
  - CUBEJS_DB_PORT=8080
  - CUBEJS_DB_USER=admin
  - CUBEJS_DB_PASS=admin
```

### External Configuration Files
```bash
# nl-service/.env (not in Git)
CUBE_API_URL=http://cube-core:4000/cubejs-api/v1
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-pro
``` 