#!/usr/bin/env python3
"""
Natural Language Interface Backend
Integrates with Gemini AI and Cube.js semantic layer
"""

import os
import json
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
import google.generativeai as genai
from datetime import datetime
import logging
from dotenv import load_dotenv
# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
CUBE_API_URL = os.getenv('CUBE_API_URL')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
GEMINI_MODEL = os.getenv('GEMINI_MODEL')
# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel(GEMINI_MODEL)

class SemanticModelManager:
    def __init__(self):
        self.semantic_model = None
        self.last_updated = None
    
    async def get_semantic_model(self):
        """Fetch semantic model from Cube API"""
        try:
            response = requests.get(f"{CUBE_API_URL}/meta")
            response.raise_for_status()
            metadata = response.json()
            
            semantic_model = {
                'cubes': []
            }
            
            for cube in metadata.get('cubes', []):
                cube_info = {
                    'name': cube.get('name'),
                    'title': cube.get('title', cube.get('name')),
                    'description': cube.get('description', ''),
                    'measures': [],
                    'dimensions': []
                }
                
                # Extract measures
                for measure in cube.get('measures', []):
                    cube_info['measures'].append({
                        'name': measure.get('name'),
                        'title': measure.get('title', measure.get('name')),
                        'type': measure.get('type'),
                        'description': measure.get('description', '')
                    })
                
                # Extract dimensions
                for dimension in cube.get('dimensions', []):
                    cube_info['dimensions'].append({
                        'name': dimension.get('name'),
                        'title': dimension.get('title', dimension.get('name')),
                        'type': dimension.get('type'),
                        'description': dimension.get('description', '')
                    })
                
                semantic_model['cubes'].append(cube_info)
            
            self.semantic_model = semantic_model
            self.last_updated = datetime.now()
            return semantic_model
            
        except Exception as e:
            logger.error(f"Failed to fetch semantic model: {e}")
            return None

class NLQueryProcessor:
    def __init__(self, semantic_manager):
        self.semantic_manager = semantic_manager
    
    def create_gemini_prompt(self, semantic_model, user_question):
        """Create structured prompt for Gemini"""
        
        cubes_description = []
        for cube in semantic_model['cubes']:
            cube_desc = f"""
{cube['name']} ({cube['title']}):
  Description: {cube['description']}
  Measures: {', '.join([f"{m['name']} ({m['type']})" for m in cube['measures']])}
  Dimensions: {', '.join([f"{d['name']} ({d['type']})" for d in cube['dimensions']])}
"""
            cubes_description.append(cube_desc)
        
        prompt = f"""
You are a business intelligence assistant with access to a data warehouse through Cube.js semantic layer.

AVAILABLE DATA CUBES:
{chr(10).join(cubes_description)}

USER QUESTION: "{user_question}"

Your task is to:
1. Understand the business question
2. Map it to appropriate cube(s), measures, and dimensions
3. Generate a valid Cube.js query
4. Suggest the best chart type for visualization

Rules:
- Use exact cube/measure/dimension names from the schema above
- For comparisons, prefer measures that show meaningful business metrics
- For time-based questions, include time dimensions
- For "by" questions (e.g., "sales by region"), use the appropriate dimension
- **IMPORTANT**: When customer information is needed, use multi-cube queries:
  - Use measures from sales cubes (PostgreSQLSales.totalSales, SnowflakeSales.totalSales)
  - Use customer dimensions from customer cubes (PostgreSQLCustomers.customerName, SnowflakeCustomers.customerName)
  - Cube.js will automatically join the cubes based on customer_id relationships
- For customer-related queries, prefer customerName over customerId
- Suggest chart types: "bar", "line", "pie", "table", "metric"

Return your response as a JSON object with this exact structure:
{{
  "understanding": "Brief explanation of what you understood from the question",
  "cubeQuery": {{
    "measures": ["exact.measure.names"],
    "dimensions": ["exact.dimension.names"],
    "filters": [],
    "order": [["measure.name", "desc"]]
  }},
  "chartType": "bar|line|pie|table|metric",
  "chartConfig": {{
    "title": "Descriptive chart title",
    "xAxis": "X-axis label",
    "yAxis": "Y-axis label"
  }},
  "sqlGenerated": "Brief description of what SQL this would generate"
}}

Examples:
- "Show me total sales" → Use totalSales measure, no dimensions, metric chart
- "Sales by region" → Use totalSales measure, region dimension, bar chart  
- "Sales by customer" → Use PostgreSQLSales.totalSales measure, PostgreSQLCustomers.customerName dimension, bar chart
- "Compare databases" → Use database comparison cube, sourceDatabase dimension
- "Top customers" → Use sales measures with customer dimensions, order by sales desc
"""
        return prompt
    
    async def process_question(self, user_question):
        """Process natural language question into Cube query"""
        try:
            # Get fresh semantic model
            logger.info("Fetching semantic model from Cube.js...")
            semantic_model = await self.semantic_manager.get_semantic_model()
            if not semantic_model:
                raise Exception("Could not fetch semantic model")
            
            logger.info(f"Semantic model fetched successfully. Found {len(semantic_model.get('cubes', []))} cubes.")
            
            # Create Gemini prompt
            logger.info("Creating Gemini prompt...")
            prompt = self.create_gemini_prompt(semantic_model, user_question)
            
            # Call Gemini
            logger.info(f"Processing question: {user_question}")
            logger.info(f"Sending prompt to Gemini...")
            try:
                response = model.generate_content(prompt)
                logger.info(f"Gemini call successful")
                
                # Log Gemini response
                logger.info(f"Gemini response received:")
                logger.info(f"Response text: {response.text}")
                logger.info(f"Response status: {response.prompt_feedback}")
            except Exception as e:
                logger.error(f"Gemini call failed: {e}")
                raise e
            
            # Parse response
            response_text = response.text.strip()
            
            # Extract JSON from response (handle markdown code blocks)
            if '```json' in response_text:
                json_start = response_text.find('```json') + 7
                json_end = response_text.find('```', json_start)
                response_text = response_text[json_start:json_end].strip()
            elif '```' in response_text:
                json_start = response_text.find('```') + 3
                json_end = response_text.rfind('```')
                response_text = response_text[json_start:json_end].strip()
            
            try:
                parsed_response = json.loads(response_text)
                return {
                    'success': True,
                    'data': parsed_response,
                    'raw_response': response.text
                }
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse Gemini response as JSON: {e}")
                logger.error(f"Raw response: {response.text}")
                return {
                    'success': False,
                    'error': 'Failed to parse AI response',
                    'raw_response': response.text
                }
                
        except Exception as e:
            logger.error(f"Error processing question: {e}")
            return {
                'success': False,
                'error': str(e)
            }

# Initialize components
semantic_manager = SemanticModelManager()
nl_processor = NLQueryProcessor(semantic_manager)

@app.route('/api/nl/health', methods=['GET'])
def health_check():
    """Health check for NL service"""
    return jsonify({
        'status': 'healthy',
        'service': 'natural-language-interface',
        'timestamp': datetime.now().isoformat(),
        'gemini_configured': GEMINI_API_KEY != 'your-gemini-api-key-here'
    })

@app.route('/api/nl/semantic-model', methods=['GET'])
def get_semantic_model():
    """Get the current semantic model"""
    try:
        import asyncio
        semantic_model = asyncio.run(semantic_manager.get_semantic_model())
        return jsonify({
            'success': True,
            'data': semantic_model,
            'last_updated': semantic_manager.last_updated.isoformat() if semantic_manager.last_updated else None
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/nl/query', methods=['POST'])
def process_nl_query():
    """Process natural language query"""
    try:
        data = request.get_json()
        if not data or 'question' not in data:
            return jsonify({'error': 'Question is required'}), 400
        
        user_question = data['question'].strip()
        if not user_question:
            return jsonify({'error': 'Question cannot be empty'}), 400
        
        # Process the question
        import asyncio
        result = asyncio.run(nl_processor.process_question(user_question))
        
        if result['success']:
            return jsonify({
                'success': True,
                'question': user_question,
                'understanding': result['data'].get('understanding'),
                'cubeQuery': result['data'].get('cubeQuery'),
                'chartType': result['data'].get('chartType'),
                'chartConfig': result['data'].get('chartConfig'),
                'sqlGenerated': result['data'].get('sqlGenerated'),
                'timestamp': datetime.now().isoformat()
            })
        else:
            return jsonify({
                'success': False,
                'question': user_question,
                'error': result.get('error'),
                'raw_response': result.get('raw_response'),
                'timestamp': datetime.now().isoformat()
            }), 500
            
    except Exception as e:
        logger.error(f"Error in process_nl_query: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/nl/execute', methods=['POST'])
def execute_nl_query():
    """Execute complete NL query flow: question → cube query → results"""
    try:
        data = request.get_json()
        if not data or 'question' not in data:
            return jsonify({'error': 'Question is required'}), 400
        
        user_question = data['question'].strip()
        
        # Step 1: Process NL question
        import asyncio
        nl_result = asyncio.run(nl_processor.process_question(user_question))
        
        if not nl_result['success']:
            return jsonify({
                'success': False,
                'error': nl_result.get('error'),
                'step': 'nl_processing'
            }), 500
        
        cube_query = nl_result['data']['cubeQuery']
        
        # Log the generated cube query
        logger.info(f"Generated cube query: {json.dumps(cube_query, indent=2)}")
        
        # Step 2: Execute Cube query with polling
        try:
            logger.info(f"Sending query to Cube.js at: {CUBE_API_URL}/load")
            cube_response = requests.post(
                f"{CUBE_API_URL}/load",
                json={'query': cube_query},
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            cube_response.raise_for_status()
            cube_data = cube_response.json()
            
            # Log Cube.js response
            logger.info(f"Cube.js response status: {cube_response.status_code}")
            logger.info(f"Cube.js response: {json.dumps(cube_data, indent=2)}")
            
            # Handle "Continue wait" responses
            if cube_data.get('error') == 'Continue wait':
                request_id = cube_data.get('requestId')
                
                # Poll for results (max 10 attempts, 2 seconds each)
                for attempt in range(50):
                    import time
                    time.sleep(2)
                    
                    poll_response = requests.get(
                        f"{CUBE_API_URL}/load",
                        params={'requestId': request_id},
                        timeout=10
                    )
                    
                    if poll_response.status_code == 200:
                        poll_data = poll_response.json()
                        
                        if poll_data.get('error') != 'Continue wait':
                            cube_data = poll_data
                            break
                    
                    logger.info(f"Polling attempt {attempt + 1} for request {request_id}")
                
                # If still waiting after polling, return the request ID for frontend polling
                if cube_data.get('error') == 'Continue wait':
                    return jsonify({
                        'success': True,
                        'question': user_question,
                        'understanding': nl_result['data'].get('understanding'),
                        'cubeQuery': cube_query,
                        'chartType': nl_result['data'].get('chartType'),
                        'chartConfig': nl_result['data'].get('chartConfig'),
                        'requestId': request_id,
                        'status': 'processing',
                        'message': 'Query is still processing. Use requestId to poll for results.',
                        'timestamp': datetime.now().isoformat()
                    })
            
            return jsonify({
                'success': True,
                'question': user_question,
                'understanding': nl_result['data'].get('understanding'),
                'cubeQuery': cube_query,
                'cubeData': cube_data,
                'chartType': nl_result['data'].get('chartType'),
                'chartConfig': nl_result['data'].get('chartConfig'),
                'timestamp': datetime.now().isoformat()
            })
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Cube API error: {e}")
            return jsonify({
                'success': False,
                'error': f'Failed to execute cube query: {str(e)}',
                'step': 'cube_execution',
                'cubeQuery': cube_query
            }), 500
            
    except Exception as e:
        logger.error(f"Error in execute_nl_query: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'step': 'general_error',
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/nl/poll-result/<request_id>', methods=['GET'])
def poll_cube_result(request_id):
    """Poll for Cube query results using request ID"""
    try:
        response = requests.get(
            f"{CUBE_API_URL}/load",
            params={'requestId': request_id},
            timeout=10
        )
        response.raise_for_status()
        
        return jsonify({
            'success': True,
            'data': response.json(),
            'timestamp': datetime.now().isoformat()
        })
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Polling error: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

if __name__ == '__main__':
    print("🤖 Starting Natural Language Interface Backend...")
    print("📊 Endpoints:")
    print("  GET  /api/nl/health - Health check")
    print("  GET  /api/nl/semantic-model - Get semantic model from Cube")
    print("  POST /api/nl/query - Process natural language question")
    print("  POST /api/nl/execute - Complete NL query execution")
    print(f"\n🌐 NL API will be available at: http://localhost:6000")
    print("🔑 Remember to set GEMINI_API_KEY environment variable")
    
    app.run(host='0.0.0.0', port=6000, debug=True)