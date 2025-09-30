# Cube.js Connection Architecture & File Structure Documentation

## Overview
This document provides complete details on how Cube.js connects to Trino and the file structure for cube models in your data analytics platform.

## Architecture Flow
```
PostgreSQL + Snowflake → Trino (Query Federation) → Cube.js (Semantic Layer) → APIs → Sigma Computing
```

## 1. Cube.js Connection to Trino

### Connection Configuration
Cube.js connects to Trino through environment variables defined in `docker-compose.yml`:

```yaml
cube-core:
  image: cubejs/cube:latest
  environment:
    - CUBEJS_DB_TYPE=trino
    - CUBEJS_DB_HOST=trino-coordinator
    - CUBEJS_DB_PORT=8080
    - CUBEJS_DB_USER=admin
    - CUBEJS_DB_PASS=
    - CUBEJS_DB_CATALOG=postgresql
    - CUBEJS_DB_SCHEMA=public
    - CUBEJS_DEV_MODE=true
    - CUBEJS_API_SECRET=secret
```

### Key Connection Parameters
- **CUBEJS_DB_TYPE**: `trino` - Tells Cube.js to use Trino driver
- **CUBEJS_DB_HOST**: `trino-coordinator` - Docker service name for Trino
- **CUBEJS_DB_PORT**: `8080` - Trino coordinator HTTP port
- **CUBEJS_DB_CATALOG**: `postgresql` - Default catalog (can be overridden in cube files)
- **CUBEJS_DB_SCHEMA**: `public` - Default schema

### Connection Flow
1. Cube.js service starts and reads environment variables
2. Establishes HTTP connection to Trino coordinator on port 8080
3. Uses Trino's SQL interface to execute queries
4. Trino federates queries across PostgreSQL and Snowflake catalogs
5. Results are cached and exposed through Cube.js APIs

## 2. File Structure & Mounting

### Directory Structure
```
trino-cube-poc/
├── model/                          # Cube.js models directory
│   ├── cubes/                      # Individual cube definitions
│   │   ├── customers.yml           # Customer analytics cube
│   │   ├── sales.yml              # Sales analytics cube
│   │   ├── snowflake_analytics.yml # Snowflake-specific cubes
│   │   └── cross_database_comparison.yml # Cross-DB comparison cubes
│   └── schema/                     # Schema definitions (if needed)
├── docker-compose.yml              # Service orchestration
├── trino-config/                   # Trino configuration
│   ├── catalog/                    # Data source connectors
│   │   ├── postgresql.properties   # PostgreSQL connector
│   │   └── snowflake.properties   # Snowflake connector
│   └── config.properties          # Trino main config
└── nl-service/                     # Natural language service
```

### Docker Volume Mounting
In `docker-compose.yml`, the cube models are mounted as:

```yaml
cube-core:
  volumes:
    - ./model:/cube/conf/schema    # Mount local model/ to container's schema directory
```

### Container Paths
- **Host Path**: `./model/` (relative to docker-compose.yml)
- **Container Path**: `/cube/conf/schema/`
- **Cube Files Location**: `/cube/conf/schema/cubes/*.yml`

## 3. Cube Model Files Structure

### File Locations
- **Local Development**: `C:\Users\OmerKhan\Desktop\trino-cube-poc\model\cubes\`
- **Container Runtime**: `/cube/conf/schema/cubes/`

### Current Cube Files

#### 3.1 customers.yml
**Path**: `model/cubes/customers.yml`
```yaml
cubes:
  - name: Customers
    sql: SELECT * FROM postgresql.public.customers
    dimensions:
      - name: customer_id
        sql: customer_id
        type: number
        primary_key: true  # Required for joins
    measures:
      - name: count
        type: count
```

#### 3.2 sales.yml
**Path**: `model/cubes/sales.yml`
```yaml
cubes:
  - name: Sales
    sql: SELECT * FROM postgresql.public.sales
    joins:
      - name: Customers
        sql: "{CUBE}.customer_id = {Customers}.customer_id"
        relationship: belongsTo
```

#### 3.3 snowflake_analytics.yml
**Path**: `model/cubes/snowflake_analytics.yml`
- Contains Snowflake-specific customer analytics
- Unified customer view joining PostgreSQL and Snowflake data
- Cross-database customer 360 models

#### 3.4 cross_database_comparison.yml
**Path**: `model/cubes/cross_database_comparison.yml`
- PostgreSQL vs Snowflake sales comparison
- Performance metrics comparison across data sources
- UNION ALL queries combining both databases

## 4. Data Source Configuration

### Trino Catalogs
Located in `trino-config/catalog/`:

#### PostgreSQL Connector
**File**: `trino-config/catalog/postgresql.properties`
```properties
connector.name=postgresql
connection-url=jdbc:postgresql://shared_postgresql:5432/testdb
connection-user=testdb_user
connection-password=testdb_password
```

#### Snowflake Connector
**File**: `trino-config/catalog/snowflake.properties`
```properties
connector.name=snowflake
connection-url=jdbc:snowflake://YOUR_ACCOUNT.snowflakecomputing.com/?user=YOUR_USER&warehouse=YOUR_WAREHOUSE&db=YOUR_DATABASE&schema=YOUR_SCHEMA
connection-user=YOUR_USER
connection-password=YOUR_PASSWORD
```

## 5. Cube.js SQL Execution

### How Queries Work
1. **API Request**: Frontend/Sigma sends query to Cube.js API
2. **SQL Generation**: Cube.js generates optimized SQL based on cube definitions
3. **Trino Execution**: SQL sent to Trino coordinator via HTTP
4. **Federation**: Trino routes queries to appropriate data sources
5. **Result Aggregation**: Trino combines results from multiple sources
6. **Caching**: Cube.js caches results for performance
7. **API Response**: JSON data returned to client

### Example SQL Flow
```sql
-- Original Cube.js query
SELECT
  customer_segment,
  SUM(total_sales)
FROM SalesComparison
WHERE data_source = 'PostgreSQL'

-- Generated Trino SQL
SELECT
  customer_segment,
  SUM(total_amount) as total_sales
FROM postgresql.public.sales s
JOIN postgresql.public.customers c ON s.customer_id = c.customer_id
WHERE 'PostgreSQL' = 'PostgreSQL'
GROUP BY customer_segment
```

## 6. Service Dependencies

### Startup Order
1. **PostgreSQL** - Data source
2. **Trino Coordinator** - Query engine
3. **Cube.js** - Semantic layer (depends on Trino)
4. **Frontend/NL Service** - API consumers (depend on Cube.js)

### Health Checks
- **Trino**: HTTP endpoint `http://trino-coordinator:8080/v1/info`
- **Cube.js**: HTTP endpoint `http://cube-core:4000/readyz`
- **PostgreSQL**: Connection test on port 5432

## 7. API Endpoints

### Cube.js APIs
- **Base URL**: `http://localhost:4000/cubejs-api/v1`
- **Meta Endpoint**: `/meta` - Schema information
- **Load Endpoint**: `/load` - Query execution
- **SQL Endpoint**: `/sql` - Raw SQL queries

### Example API Usage
```bash
# Get cube metadata
curl http://localhost:4000/cubejs-api/v1/meta

# Execute cube query
curl -X POST http://localhost:4000/cubejs-api/v1/load \
  -H "Content-Type: application/json" \
  -d '{"query": {"measures": ["Sales.totalAmount"], "dimensions": ["Sales.region"]}}'
```

## 8. Development Workflow

### Adding New Cubes
1. Create new `.yml` file in `model/cubes/`
2. Define cube with SQL, dimensions, and measures
3. Restart Cube.js service: `docker compose restart cube-core`
4. Test in Cube.js playground: `http://localhost:4000`

### Modifying Existing Cubes
1. Edit `.yml` files in `model/cubes/`
2. Changes are hot-reloaded (CUBEJS_DEV_MODE=true)
3. Refresh Cube.js playground to see updates

### Cross-Database Queries
```yaml
# Example: Joining PostgreSQL and Snowflake
sql: |
  SELECT
    pg.customer_id,
    pg.customer_name,
    sf.lifetime_value
  FROM postgresql.public.customers pg
  LEFT JOIN snowflake.analytics.customer_metrics sf
    ON pg.customer_id = sf.customer_id
```

## 9. Performance Optimization

### Caching Strategy
- **Pre-aggregations**: Define in cube files for faster queries
- **Refresh schedules**: Automated cache updates
- **Partitioning**: Time-based partitions for large datasets

### Trino Optimization
- **Predicate pushdown**: Filters pushed to data sources
- **Join optimization**: Efficient cross-database joins
- **Parallel execution**: Multiple worker nodes for large queries

## 10. Troubleshooting

### Common Issues
1. **Connection Failed**: Check Trino coordinator health
2. **Cube Compilation Error**: Verify primary keys in joined cubes
3. **Query Timeout**: Optimize SQL or increase timeout settings
4. **Mount Issues**: Verify volume paths in docker-compose.yml

### Log Locations
- **Cube.js Logs**: `docker compose logs cube-core`
- **Trino Logs**: `docker compose logs trino-coordinator`
- **PostgreSQL Logs**: `docker compose logs shared_postgresql`

## 11. Security Considerations

### Authentication
- Trino: No authentication in development (admin user)
- Cube.js: API secret for production deployment
- Data Sources: Individual credentials per catalog

### Network Security
- Services communicate within Docker network
- External access only through defined ports
- Sensitive credentials in environment variables

This documentation provides complete coverage of how Cube.js connects to your Trino-based data federation platform and manages cube model files.