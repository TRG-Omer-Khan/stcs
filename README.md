# Trino + Cube.js + NL Service Platform

A streamlined data platform with Trino query engine, Cube.js analytics, and AI-powered natural language interface.

## 🏗️ Architecture Overview

This platform provides a clean, focused setup with shared resources:

### Core Infrastructure
- **PostgreSQL**: Shared database serving all services
- **Trino**: Distributed SQL query engine

### Service Components

#### 🎯 Core Services
```bash
docker compose up postgresql trino
```
- PostgreSQL (shared)
- Trino query engine

#### 📊 Data Platform Services
```bash
docker compose up cube trino-api trino-frontend
```
- Cube.js analytics platform
- Trino API service
- Trino frontend


#### 🤖 AI/Natural Language Services
```bash
docker compose up nl-service chat-ui
```
- Natural language processing service
- Chat UI interface

## 🚀 Quick Start

### 1. Start All Services
```bash
docker compose up -d
```

### 2. Start Specific Services
```bash
# Start only core infrastructure
docker compose up -d postgresql trino

# Start data platform services
docker compose up -d cube trino-api trino-frontend

# Start AI services
docker compose up -d nl-service chat-ui
```

### 3. Check Service Status
```bash
docker compose ps
```

### 4. View Logs
```bash
# All services
docker compose logs

# Specific service
docker compose logs trino
```

## 🌐 Service URLs

### Core Services
- **PostgreSQL**: `localhost:5432` (postgres/password)
- **Trino**: `http://localhost:8080`

### Data Platform Services
- **Trino Frontend**: `http://localhost:3000`
- **Trino API**: `http://localhost:5001`
- **Cube.js API**: `http://localhost:4000`
- **Cube.js Dashboard**: `http://localhost:3001`

### AI Services
- **NL Service**: `http://localhost:6001`
- **Chat UI**: `http://localhost:7001`

## 📊 Data Models

The platform includes sample data models:

### PostgreSQL Tables
- **customers**: Customer information with registration dates
- **sales**: Sales transactions with product details

### Cube.js Models
- **PostgreSQLSales**: Sales analytics with measures and dimensions
- **PostgreSQLCustomers**: Customer analytics with registration data

## 🤖 Natural Language Interface

The NL service provides AI-powered query capabilities:

### Features
- Natural language to SQL conversion
- Integration with Cube.js analytics
- Real-time query execution
- Interactive chat interface

### Example Queries
- "What are our total sales?"
- "Show me sales by region"
- "Which category has the highest sales?"

## 🔧 Configuration

### Environment Variables
- `CUBEJS_DB_TYPE=trino`: Database type
- `CUBEJS_DB_HOST=trino-coordinator`: Trino host
- `CUBEJS_DB_PORT=8080`: Trino port
- `CUBEJS_DB_USER=admin`: Database user
- `CUBEJS_DB_PASS=admin`: Database password

### NL Service Configuration
Create `nl-service/.env` with:
```
CUBE_API_URL=http://cube-core:4000/cubejs-api/v1
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-pro
```

## 🛠️ Development

### Adding New Data Sources
1. Add catalog configuration in `trino-config/catalog/`
2. Create cube models in `model/cubes/`
3. Update NL service prompts if needed

### Customizing Cube.js Models
- Edit YAML files in `model/cubes/`
- Restart Cube.js to reload models
- Test queries via Cube.js API

## 📝 API Endpoints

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

## 🐛 Troubleshooting

### Common Issues
1. **Port Conflicts**: Change ports in docker-compose.yml if needed
2. **Database Connection**: Verify PostgreSQL is running and accessible
3. **Cube.js Models**: Check YAML syntax and table references
4. **NL Service**: Ensure Gemini API key is configured

### Logs
```bash
# Check specific service logs
docker compose logs trino
docker compose logs cube
docker compose logs nl-service
``` 