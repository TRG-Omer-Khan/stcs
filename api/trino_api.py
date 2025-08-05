#!/usr/bin/env python3
"""
Simple Flask API to connect frontend to Trino
This handles the actual query execution against Trino
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import trino
import time
import logging
from datetime import datetime
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Trino connection configuration
TRINO_CONFIG = {
    'host': os.getenv('TRINO_HOST', 'localhost'),
    'port': int(os.getenv('TRINO_PORT', '8080')),
    'user': os.getenv('TRINO_USER', 'admin'),
    'catalog': 'postgresql',
    'schema': 'public'
}

def get_trino_connection(catalog='postgresql', schema='testdb'):
    """Create Trino connection with specified catalog and schema"""
    return trino.dbapi.connect(
        host=TRINO_CONFIG['host'],
        port=TRINO_CONFIG['port'],
        user=TRINO_CONFIG['user'],
        catalog=catalog,
        schema=schema,
    )

@app.route('/api/health', methods=['GET'])
def health_check():
    """Check if Trino is accessible"""
    try:
        conn = get_trino_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        return jsonify({
            'status': 'healthy',
            'trino_version': 'connected',
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/catalogs', methods=['GET'])
def get_catalogs():
    """Get available catalogs from Trino"""
    try:
        conn = get_trino_connection()
        cursor = conn.cursor()
        cursor.execute("SHOW CATALOGS")
        catalogs = [row[0] for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        
        return jsonify({
            'catalogs': catalogs,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to get catalogs: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/schemas/<catalog>', methods=['GET'])
def get_schemas(catalog):
    """Get available schemas for a catalog"""
    try:
        # Use appropriate default schema based on catalog
        default_schema = 'trino' if catalog == 'snowflake' else 'testdb'
        conn = get_trino_connection(catalog=catalog, schema=default_schema)
        cursor = conn.cursor()
        cursor.execute(f"SHOW SCHEMAS FROM {catalog}")
        schemas = [row[0] for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        
        return jsonify({
            'catalog': catalog,
            'schemas': schemas,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to get schemas for {catalog}: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/test-connection/<source>', methods=['POST'])
def test_connection(source):
    """Test connection to specific data source"""
    try:
        catalog_mapping = {
            'postgresql': ('postgresql', 'public'),
            'snowflake': ('snowflake', 'trino')
        }
        
        if source not in catalog_mapping:
            return jsonify({'error': f'Unknown source: {source}'}), 400
        
        catalog, schema = catalog_mapping[source]
        
        start_time = time.time()
        conn = get_trino_connection(catalog=catalog, schema=schema)
        cursor = conn.cursor()
        
        # Simple test query
        cursor.execute("SELECT 1 as test")
        result = cursor.fetchone()
        
        connection_time = time.time() - start_time
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'source': source,
            'catalog': catalog,
            'schema': schema,
            'connection_time': round(connection_time, 3),
            'status': 'online',
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Connection test failed for {source}: {str(e)}")
        return jsonify({
            'success': False,
            'source': source,
            'status': 'offline',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/query', methods=['POST'])
def execute_query():
    """Execute SQL query via Trino"""
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({'error': 'Query is required'}), 400
            
        query = data['query'].strip()
        source = data.get('source', 'postgresql')
        
        if not query:
            return jsonify({'error': 'Query cannot be empty'}), 400
        
        # Determine catalog and schema based on source
        catalog_mapping = {
            'postgresql': ('postgresql', 'public'),
            'snowflake': ('snowflake', 'public'),  # adjust as needed
            'cross-db': ('postgresql', 'public')   # for cross-db queries
        }
        
        catalog, schema = catalog_mapping.get(source, ('postgresql', 'public'))
        
        # Record start time
        start_time = time.time()
        
        # Execute query
        conn = get_trino_connection(catalog=catalog, schema=schema)
        cursor = conn.cursor()
        
        logger.info(f"Executing query on {source}: {query[:100]}...")
        cursor.execute(query)
        
        # Fetch results
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        rows = cursor.fetchall()
        
        execution_time = time.time() - start_time
        
        cursor.close()
        conn.close()
        
        # Format results
        result_data = []
        for row in rows:
            result_data.append(dict(zip(columns, row)))
        
        return jsonify({
            'success': True,
            'data': result_data,
            'columns': columns,
            'row_count': len(result_data),
            'execution_time': round(execution_time, 3),
            'source': source,
            'query': query,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Query execution failed: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/explain', methods=['POST'])
def explain_query():
    """Get query execution plan"""
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({'error': 'Query is required'}), 400
            
        query = data['query'].strip()
        source = data.get('source', 'postgresql')
        
        # Add EXPLAIN to the query
        explain_query = f"EXPLAIN (TYPE DISTRIBUTED, FORMAT TEXT) {query}"
        
        catalog_mapping = {
            'postgresql': ('postgresql', 'public'),
            'snowflake': ('snowflake', 'trino'),
            'cross-db': ('postgresql', 'public')
        }

        catalog, schema = catalog_mapping.get(source, ('postgresql', 'public'))

        conn = get_trino_connection(catalog=catalog, schema=schema)
        cursor = conn.cursor()
        
        cursor.execute(explain_query)
        plan = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        # Format execution plan
        plan_text = '\n'.join([row[0] for row in plan])
        
        return jsonify({
            'success': True,
            'execution_plan': plan_text,
            'source': source,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"EXPLAIN failed: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

if __name__ == '__main__':
    print("🚀 Starting Trino API Backend...")
    print("📊 Available endpoints:")
    print("  GET  /api/health - Health check")
    print("  GET  /api/catalogs - List catalogs")
    print("  GET  /api/schemas/<catalog> - List schemas")
    print("  POST /api/query - Execute SQL query")
    print("  POST /api/explain - Get query execution plan")
    print("  POST /api/test-connection/<source> - Test connection")
    print("\n🌐 API will be available at: http://localhost:5000")
    print("🎯 Frontend will connect to this API\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)