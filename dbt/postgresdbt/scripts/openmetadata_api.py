#!/usr/bin/env python3
"""
OpenMetadata API Integration Script
Handles business glossary updates, table metadata updates, and asset linking
Called by Airflow DAG: data_ingestion_pipeline
"""

import requests
import json
import logging
from datetime import datetime
import sys
import argparse
import os

# Configure logging for Airflow
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class OpenMetadataAPI:
    def __init__(self, base_url="http://openmetadata-server:8585", username="admin", password="admin"):
        """Initialize OpenMetadata API client"""
        self.base_url = base_url
        self.username = username
        self.password = password
        self.session = requests.Session()
        # Get the token from an environment variable set by Airflow
        jwt_token = os.getenv('OPENMETADATA_JWT')

        if not jwt_token:
            logger.error("FATAL: OPENMETADATA_JWT environment variable not set.")
            # This will cause the script to fail if the token is missing
            raise ValueError("Authentication token not found.")

        # Set the authentication header for all subsequent requests
        self.session.headers.update({
            'Authorization': f'Bearer {jwt_token}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
        
        logger.info("OpenMetadataAPI client initialized with JWT token.")
        
        # --- END OF MODIFICATIONS ---
        
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
        
        # Business glossary terms and definitions
        self.business_terms = {
            'Customer': {
                'description': 'A person or organization that purchases products or services',
                'synonyms': ['Client', 'Buyer', 'Purchaser'],
                'related_terms': ['Customer ID', 'Customer Name', 'Customer Email']
            },
            'Sales': {
                'description': 'The exchange of goods or services for money',
                'synonyms': ['Revenue', 'Transactions', 'Orders'],
                'related_terms': ['Sales Amount', 'Sales Date', 'Sales Rep']
            },
            'Product': {
                'description': 'An item or service offered for sale',
                'synonyms': ['Item', 'Good', 'Merchandise'],
                'related_terms': ['Product Name', 'Product Category', 'Product Price']
            },
            'Revenue': {
                'description': 'Income generated from business activities',
                'synonyms': ['Income', 'Earnings', 'Sales'],
                'related_terms': ['Total Revenue', 'Revenue Growth', 'Revenue Region']
            },
            'Customer ID': {
                'description': 'Unique identifier for a customer',
                'synonyms': ['Customer Number', 'Client ID'],
                'related_terms': ['Customer', 'Customer Name']
            },
            'Customer Name': {
                'description': 'Name of the customer or organization',
                'synonyms': ['Client Name', 'Company Name'],
                'related_terms': ['Customer', 'Customer ID']
            },
            'Sales Amount': {
                'description': 'Total monetary value of a sale',
                'synonyms': ['Transaction Amount', 'Order Value'],
                'related_terms': ['Sales', 'Revenue', 'Unit Price']
            },
            'Product Category': {
                'description': 'Classification of products by type',
                'synonyms': ['Product Type', 'Category'],
                'related_terms': ['Product', 'Electronics', 'Furniture', 'Office Supplies']
            }
        }

    def test_connection(self):
        """Test connection to OpenMetadata server"""
        try:
            # Try different endpoints to test connection
            endpoints = [
                f"{self.base_url}/api/v1/system/config",
                f"{self.base_url}/api/v1/health",
                f"{self.base_url}/healthcheck"
            ]
            
            for endpoint in endpoints:
                try:
                    response = self.session.get(endpoint)
                    if response.status_code == 200:
                        logger.info(f"Successfully connected to OpenMetadata server via {endpoint}")
                        return True
                    else:
                        logger.warning(f"Endpoint {endpoint} returned {response.status_code}")
                except Exception as e:
                    logger.warning(f"Failed to connect to {endpoint}: {e}")
            
            logger.error("Failed to connect to OpenMetadata server via any endpoint")
            return False
            
        except Exception as e:
            logger.error(f"Connection error: {e}")
            return False

    def create_glossary(self, glossary_name="Business Glossary"):
        """Create a business glossary"""
        try:
            glossary_data = {
                "name": glossary_name,
                "displayName": glossary_name,
                "description": "Business glossary for sales and customer data",
                "reviewers": [],
                "tags": [],
                "mutuallyExclusive": False
            }
            
            response = self.session.post(
                f"{self.base_url}/api/v1/glossaries",
                json=glossary_data
            )
            
            if response.status_code == 201:
                logger.info(f"Successfully created glossary: {glossary_name}")
                return response.json()
            else:
                logger.warning(f"Glossary creation response: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to create glossary: {e}")
            return None

    def create_glossary_term(self, glossary_id, term_name, term_data):
        """Create a glossary term"""
        try:
            term_payload = {
                "name": term_name,
                "displayName": term_name,
                "description": term_data['description'],
                "synonyms": term_data.get('synonyms', []),
                "tags": []
            }
            
            response = self.session.post(
                f"{self.base_url}/api/v1/glossaries/{glossary_id}/terms",
                json=term_payload
            )
            
            if response.status_code == 201:
                logger.info(f"Successfully created term: {term_name}")
                return response.json()
            else:
                logger.warning(f"Term creation response: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to create term {term_name}: {e}")
            return None

    def update_table_metadata(self, table_fqn, metadata_updates):
        """Update table metadata with descriptions and tags"""
        try:
            # First get the current table metadata
            response = self.session.get(f"{self.base_url}/api/v1/tables/{table_fqn}")
            
            if response.status_code != 200:
                logger.error(f"Failed to get table metadata: {response.status_code}")
                return False
                
            table_data = response.json()
            
            # Update the metadata
            if 'description' in metadata_updates:
                table_data['description'] = metadata_updates['description']
            
            if 'tags' in metadata_updates:
                table_data['tags'] = metadata_updates['tags']
            
            # Update the table
            update_response = self.session.put(
                f"{self.base_url}/api/v1/tables/{table_fqn}",
                json=table_data
            )
            
            if update_response.status_code == 200:
                logger.info(f"Successfully updated table metadata: {table_fqn}")
                return True
            else:
                logger.error(f"Failed to update table: {update_response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to update table metadata: {e}")
            return False

    def link_glossary_to_asset(self, glossary_term_id, asset_fqn, asset_type="table"):
        """Link a glossary term to a specific asset"""
        try:
            link_data = {
                "entity": {
                    "id": asset_fqn,
                    "type": asset_type
                }
            }
            
            response = self.session.post(
                f"{self.base_url}/api/v1/glossaryTerms/{glossary_term_id}/related",
                json=link_data
            )
            
            if response.status_code == 200:
                logger.info(f"Successfully linked term to asset: {asset_fqn}")
                return True
            else:
                logger.warning(f"Asset linking response: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to link term to asset: {e}")
            return False

    def update_business_glossary(self):
        """Update the business glossary with terms and definitions"""
        logger.info("Starting business glossary update...")
        
        if not self.test_connection():
            logger.error("Cannot connect to OpenMetadata server")
            return False
        
        # Create or get glossary
        glossary = self.create_glossary()
        if not glossary:
            logger.error("Failed to create/get glossary")
            return False
        
        glossary_id = glossary['id']
        logger.info(f"Using glossary ID: {glossary_id}")
        
        # Create business terms
        created_terms = {}
        for term_name, term_data in self.business_terms.items():
            term = self.create_glossary_term(glossary_id, term_name, term_data)
            if term:
                created_terms[term_name] = term['id']
        
        logger.info(f"Created {len(created_terms)} business terms")
        return created_terms

    def update_table_metadata_with_business_context(self):
        """Update table metadata with business context"""
        logger.info("Starting table metadata updates...")
        
        # Define table metadata updates
        table_updates = {
            "postgresql.public.customers": {
                "description": "Customer information including contact details and registration data",
                "tags": ["customer", "sales", "business"]
            },
            "postgresql.public.sales": {
                "description": "Sales transactions with product details, quantities, and revenue information",
                "tags": ["sales", "revenue", "transactions", "business"]
            }
        }
        
        success_count = 0
        for table_fqn, updates in table_updates.items():
            if self.update_table_metadata(table_fqn, updates):
                success_count += 1
        
        logger.info(f"Updated metadata for {success_count} tables")
        return success_count

    def link_glossary_terms_to_assets(self, created_terms):
        """Link business terms to database assets"""
        logger.info("Starting asset linking...")
        
        # Define asset mappings
        asset_mappings = {
            "Customer": ["postgresql.public.customers"],
            "Customer ID": ["postgresql.public.customers"],
            "Customer Name": ["postgresql.public.customers"],
            "Sales": ["postgresql.public.sales"],
            "Sales Amount": ["postgresql.public.sales"],
            "Product": ["postgresql.public.sales"],
            "Product Category": ["postgresql.public.sales"],
            "Revenue": ["postgresql.public.sales"]
        }
        
        linked_count = 0
        for term_name, assets in asset_mappings.items():
            if term_name in created_terms:
                term_id = created_terms[term_name]
                for asset_fqn in assets:
                    if self.link_glossary_to_asset(term_id, asset_fqn):
                        linked_count += 1
        
        logger.info(f"Linked {linked_count} terms to assets")
        return linked_count

    def verify_metadata_sync(self):
        """Verify that metadata is properly synchronized"""
        logger.info("Verifying metadata synchronization...")
        
        try:
            # Check if tables exist in OpenMetadata
            tables_response = self.session.get(f"{self.base_url}/api/v1/tables")
            if tables_response.status_code == 200:
                tables = tables_response.json()
                logger.info(f"Found {len(tables.get('data', []))} tables in OpenMetadata")
            
            # Check if glossary terms exist
            glossary_response = self.session.get(f"{self.base_url}/api/v1/glossaryTerms")
            if glossary_response.status_code == 200:
                terms = glossary_response.json()
                logger.info(f"Found {len(terms.get('data', []))} glossary terms in OpenMetadata")
            
            logger.info("Metadata synchronization verification completed")
            return True
            
        except Exception as e:
            logger.error(f"Metadata verification failed: {e}")
            return False

def main():
    """Main function for command-line execution"""
    parser = argparse.ArgumentParser(description='OpenMetadata API Integration')
    parser.add_argument('--glossary', action='store_true', help='Update business glossary')
    parser.add_argument('--table-metadata', action='store_true', help='Update table metadata')
    parser.add_argument('--link-assets', action='store_true', help='Link glossary terms to assets')
    parser.add_argument('--verify', action='store_true', help='Verify metadata synchronization')
    parser.add_argument('--all', action='store_true', help='Run all operations')
    
    args = parser.parse_args()
    
    try:
        api = OpenMetadataAPI()
        
        if args.all or (not any([args.glossary, args.table_metadata, args.link_assets, args.verify])):
            # Run all operations if no specific argument is provided
            logger.info("Running all OpenMetadata operations...")
            created_terms = api.update_business_glossary()
            api.update_table_metadata_with_business_context()
            if created_terms:
                api.link_glossary_terms_to_assets(created_terms)
            api.verify_metadata_sync()
        else:
            # Run specific operations based on arguments
            if args.glossary:
                logger.info("Updating business glossary...")
                api.update_business_glossary()
            
            if args.table_metadata:
                logger.info("Updating table metadata...")
                api.update_table_metadata_with_business_context()
            
            if args.link_assets:
                logger.info("Linking glossary terms to assets...")
                # For linking, we need terms to exist first
                created_terms = api.update_business_glossary()
                if created_terms:
                    api.link_glossary_terms_to_assets(created_terms)
            
            if args.verify:
                logger.info("Verifying metadata synchronization...")
                api.verify_metadata_sync()
        
        print("OpenMetadata integration completed successfully!")
        sys.exit(0)
        
    except Exception as e:
        logger.error(f"OpenMetadata integration failed: {e}")
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 