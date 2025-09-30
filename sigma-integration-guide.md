# Sigma Computing Integration with Cube.js

## Connection Setup

### 1. In Sigma Computing Admin Panel:

**Add New Data Connection:**
- Connection Type: `REST API` or `Custom Connector`
- Base URL: `http://your-cube-server:4000/cubejs-api/v1`
- Authentication: `API Key` (if you add auth to Cube.js)

### 2. Cube.js Configuration for Sigma:

```yaml
# Add to your Cube.js config
context:
  COMPILE_CONTEXT:
    sigma_integration: true

# Enable CORS for Sigma domain
cors:
  origin: ["https://your-sigma-instance.sigmacomputing.com"]
```

### 3. Sample API Endpoints for Sigma:

**Get Available Metrics:**
```bash
GET http://localhost:4000/cubejs-api/v1/meta
```

**Query Sales by Region:**
```bash
POST http://localhost:4000/cubejs-api/v1/load
{
  "query": {
    "measures": ["sales.total_amount", "sales.count"],
    "dimensions": ["sales.region", "customers.city"],
    "timeDimensions": [{
      "dimension": "sales.sale_date",
      "granularity": "month"
    }]
  }
}
```

### 4. Benefits for Sigma Users:

1. **Pre-calculated Metrics**: Sigma gets fast responses from Cube.js cache
2. **Cross-source Data**: Query PostgreSQL + Snowflake data together
3. **Consistent Definitions**: Same "revenue" calculation everywhere
4. **Real-time Updates**: Cube.js refresh policies keep data current

## Data Flow Example:

```
PostgreSQL (orders) + Snowflake (customer analytics)
         ↓
    Trino (joins the data)
         ↓
    Cube.js (caches & aggregates)
         ↓
    Sigma (beautiful dashboards)
```

## Sample Cube.js Models for Sigma:

### Cross-Database Customer 360:
```yaml
cubes:
  - name: CustomerAnalytics
    sql: |
      SELECT
        pg.customer_id,
        pg.customer_name,
        pg.registration_date,
        sf.lifetime_value,
        sf.predicted_churn_probability,
        sf.segment
      FROM postgresql.public.customers pg
      JOIN snowflake.analytics.customer_metrics sf
        ON pg.customer_id = sf.customer_id

    measures:
      - name: totalCustomers
        type: count
        title: Total Customers

      - name: avgLifetimeValue
        sql: lifetime_value
        type: avg
        title: Average Customer LTV
        format: currency

      - name: churnRisk
        type: count
        title: High Churn Risk Customers
        filters:
          - sql: "{CUBE}.predicted_churn_probability > 0.7"

    dimensions:
      - name: segment
        sql: segment
        type: string
        title: Customer Segment

      - name: registrationMonth
        sql: DATE_TRUNC('month', registration_date)
        type: time
        title: Registration Month

    preAggregations:
      - name: monthlyMetrics
        measures: [totalCustomers, avgLifetimeValue, churnRisk]
        dimensions: [segment]
        timeDimension: registrationMonth
        granularity: month
        refreshKey:
          every: 1 hour
```