# Trino Test Platform - Unified Architecture

A comprehensive data platform with Trino query engine, OpenMetadata, Cube.js analytics, and AI-powered natural language interface.

## 🏗️ Architecture Overview

This platform consolidates multiple services into a single, manageable Docker Compose setup with shared resources:

### Core Infrastructure (Always Running)
- **PostgreSQL**: Shared database serving all services
- **Elasticsearch**: Search and indexing for OpenMetadata
- **Trino**: Distributed SQL query engine

### Service Profiles

#### 🎯 Core Services
```bash
./manage.sh start core
```
- PostgreSQL (shared)
- Elasticsearch (shared) 
- Trino query engine

#### 📊 Data Platform Services
```bash
./manage.sh start data-platform
```
- Cube.js analytics platform
- Trino API service
- Trino frontend
- DBT for data transformation

#### 🏷️ OpenMetadata Services
```bash
./manage.sh start openmetadata
```
- OpenMetadata server
- Ingestion service
- Migration service

#### 🤖 AI/Natural Language Services
```bash
./manage.sh start ai-services
```
- Natural language processing service
- Chat UI interface

#### 🔄 Orchestration Services
```bash
./manage.sh start orchestration
```
- Airflow web server
- Airflow scheduler

## 🚀 Quick Start

### 1. Start All Services
```bash
./manage.sh start
```

### 2. Start Specific Profile
```bash
# Start only core infrastructure
./manage.sh start core

# Start data platform services
./manage.sh start data-platform

# Start OpenMetadata
./manage.sh start openmetadata
```

### 3. Check Service Status
```bash
./manage.sh status
```

### 4. View Logs
```bash
# All services
./manage.sh logs

# Specific service
./manage.sh logs trino
```

## 🌐 Service URLs

### Core Services
- **PostgreSQL**: `localhost:5432` (postgres/password)
- **Elasticsearch**: `http://localhost:9200`
- **Trino**: `http://localhost:8080`

### Data Platform Services
- **Trino Frontend**: `http://localhost:3000`
- **Trino API**: `http://localhost:5000`
- **Cube.js API**: `http://localhost:4000`
- **Cube.js Dashboard**: `http://localhost:3001`

### OpenMetadata Services
- **OpenMetadata Server**: `http://localhost:8585`
- **OpenMetadata Admin**: `http://localhost:8586`
- **Ingestion Service**: `http://localhost:8080`

### AI Services
- **NL Service**: `http://localhost:6001`
- **Chat UI**: `http://localhost:7000`

### Orchestration Services
- **Airflow**: `http://localhost:8081` (admin/admin)

## 🛠️ Management Commands

### Service Management
```bash
# Start services
./manage.sh start [profile]

# Stop services
./manage.sh stop [profile]

# Restart services
./manage.sh restart [profile]

# Show status
./manage.sh status

# View logs
./manage.sh logs [service]

# Clean up everything
./manage.sh clean
```

### Docker Compose Commands
```bash
# Start all services
docker-compose up -d

# Start with specific profile
docker-compose --profile data-platform up -d

# View logs
docker-compose logs -f [service]

# Stop services
docker-compose down
```

## 📁 Project Structure

```
trino_test_platform/
├── docker-compose.yml          # Unified Docker Compose configuration
├── manage.sh                   # Management script
├── init-data/                  # Database initialization scripts
│   ├── 01-create-tables.sql   # Sample data tables
│   ├── 02-create-openmetadata-db.sql
│   └── 03-created-airflow-db.sql
├── trino-config/              # Trino configuration
├── api/                       # Trino API service
├── frontend/                  # Trino frontend
├── chat-ui/                   # Chat interface
├── nl-service/                # Natural language service
├── dbt/                       # DBT transformations
├── airflow/                   # Airflow DAGs
├── model/                     # Cube.js models
└── cube.js                    # Cube.js configuration
```

## 🔧 Configuration

### Database Setup
The platform uses a single PostgreSQL instance with multiple databases:
- `testdb`: Sample data for Trino queries
- `openmetadata_db`: OpenMetadata metadata store
- `airflow_db`: Airflow metadata

### Environment Variables
Create a `.env` file for custom configuration:
```bash
# OpenMetadata Configuration
OPENMETADATA_CLUSTER_NAME=openmetadata
SERVER_PORT=8585
DB_USER=openmetadata_user
DB_USER_PASSWORD=openmetadata_password

# Airflow Configuration
AIRFLOW_DB_USER=airflow_user
AIRFLOW_DB_PASSWORD=airflow_pass
```

## 🔍 Troubleshooting

### Common Issues

1. **Port Conflicts**
   ```bash
   # Check what's using a port
   lsof -i :5432
   ```

2. **Service Not Starting**
   ```bash
   # Check logs
   ./manage.sh logs [service]
   
   # Check service status
   ./manage.sh status
   ```

3. **Database Connection Issues**
   ```bash
   # Connect to PostgreSQL
   docker exec -it shared_postgresql psql -U postgres
   ```

4. **Clean Restart**
   ```bash
   # Stop everything
   ./manage.sh stop
   
   # Clean up
   ./manage.sh clean
   
   # Start fresh
   ./manage.sh start
   ```

### Health Checks
All services include health checks. Monitor them with:
```bash
docker-compose ps
```

## 🧪 Testing

### Test Trino Connection
```bash
# Connect to Trino CLI
docker exec -it trino-cli trino --server trino-coordinator:8080

# Run a test query
SELECT * FROM postgresql.public.sales LIMIT 5;
```

### Test API Endpoints
```bash
# Test Trino API
curl -X POST http://localhost:5000/api/query \
  -H "Content-Type: application/json" \
  -d '{"query": "SELECT * FROM postgresql.public.sales LIMIT 5"}'

# Test Cube.js API
curl -X POST http://localhost:4000/cubejs-api/v1/load \
  -H "Content-Type: application/json" \
  -d '{"measures": ["PostgreSQLSales.totalSales"]}'
```

## 📈 Monitoring

### Service Monitoring
- **Trino**: `http://localhost:8080/ui/`
- **OpenMetadata**: `http://localhost:8585`
- **Airflow**: `http://localhost:8081`
- **Elasticsearch**: `http://localhost:9200/_cluster/health`

### Logs
```bash
# All services
./manage.sh logs

# Specific service
./manage.sh logs trino
./manage.sh logs openmetadata-server
```

## 🔄 Migration from Old Setup

If you're migrating from the previous dual-compose setup:

1. **Backup existing data**
   ```bash
   docker-compose -f docker-compose.yml down
   docker-compose -f openmetadata/docker-compose-postgres.yml down
   ```

2. **Start new unified setup**
   ```bash
   ./manage.sh start
   ```

3. **Verify services**
   ```bash
   ./manage.sh status
   ```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test with different profiles
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License. 