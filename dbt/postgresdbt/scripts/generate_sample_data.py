#!/usr/bin/env python3
"""
Data Generation Service for Trino Test Platform
Generates realistic sales and customer data for PostgreSQL tables
Called by Airflow DAG: data_ingestion_pipeline
"""

import psycopg2
import random
import sys
import os
from datetime import datetime, timedelta
from faker import Faker
import logging

# Configure logging for Airflow
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class SampleDataGenerator:
    def __init__(self, db_config=None):
        """Initialize the data generator with database configuration"""
        self.db_config = db_config or {
            'host': 'shared_postgresql',
            'port': 5432,
            'database': 'testdb',
            'user': 'testdb_user',
            'password': 'testdb_password'
        }
        self.fake = Faker()
        
        # Business data constants
        self.products = {
            'Electronics': [
                'Laptop Pro', 'Wireless Mouse', 'Smartphone', 'Tablet', 'Headphones',
                'Bluetooth Speaker', 'Webcam', 'Keyboard', 'Monitor', 'Printer'
            ],
            'Furniture': [
                'Office Chair', 'Standing Desk', 'Conference Table', 'Filing Cabinet',
                'Bookshelf', 'Coffee Table', 'Desk Lamp', 'Storage Unit', 'Whiteboard', 'Couch'
            ],
            'Office Supplies': [
                'Notebook', 'Pen Set', 'Stapler', 'Paper Shredder', 'Calculator',
                'Whiteboard Markers', 'File Folders', 'Tape Dispenser', 'Paper Clips', 'Sticky Notes'
            ]
        }
        
        self.regions = ['North', 'South', 'East', 'West', 'Central']
        self.sales_reps = ['John Smith', 'Jane Doe', 'Bob Wilson', 'Alice Brown', 'Mike Johnson', 'Sarah Davis']
        self.cities = ['San Francisco', 'New York', 'Austin', 'Chicago', 'Seattle', 'Boston', 'Denver', 'Miami']
        self.states = ['CA', 'NY', 'TX', 'IL', 'WA', 'MA', 'CO', 'FL']

    def connect_to_database(self):
        """Establish database connection"""
        try:
            conn = psycopg2.connect(**self.db_config)
            logger.info("Successfully connected to PostgreSQL database")
            return conn
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            raise

    def generate_customer_data(self, num_customers=20):
        """Generate realistic customer data"""
        customers = []
        
        for i in range(num_customers):
            customer = {
                'customer_name': self.fake.company(),
                'email': self.fake.email(),
                'phone': self.fake.phone_number()[:20],  # Limit to 20 characters
                'address': self.fake.street_address(),
                'city': random.choice(self.cities),
                'state': random.choice(self.states),
                'zip_code': self.fake.postcode()[:10],  # Limit to 10 characters
                'registration_date': self.fake.date_between(start_date='-2y', end_date='today')
        }
            customers.append(customer)
        
        return customers

    def generate_sales_data(self, num_sales=100, existing_customer_ids=None):
        """Generate realistic sales data"""
        sales = []
        
        # Get existing customer IDs if provided, otherwise generate new ones
        if existing_customer_ids:
            customer_ids = existing_customer_ids
        else:
            # Generate some customer IDs (assuming we have customers 1-20)
            customer_ids = list(range(1, 21))
        
        # Generate sales over the last 6 months
        end_date = datetime.now()
        start_date = end_date - timedelta(days=180)
        
        for i in range(num_sales):
            # Random product and category
            category = random.choice(list(self.products.keys()))
            product_name = random.choice(self.products[category])
            
            # Random sale date within last 6 months
            sale_date = self.fake.date_between(start_date=start_date, end_date=end_date)
            
            # Realistic pricing based on category
            if category == 'Electronics':
                unit_price = random.uniform(50, 2000)
            elif category == 'Furniture':
                unit_price = random.uniform(100, 800)
            else:  # Office Supplies
                unit_price = random.uniform(5, 100)
            
            quantity = random.randint(1, 10)
            total_amount = unit_price * quantity
            
            sale = {
                'customer_id': random.choice(customer_ids),
                'product_name': product_name,
                'category': category,
                'sale_date': sale_date,
                'quantity': quantity,
                'unit_price': round(unit_price, 2),
                'total_amount': round(total_amount, 2),
                'region': random.choice(self.regions),
                'sales_rep': random.choice(self.sales_reps)
            }
            sales.append(sale)
        
        return sales

    def insert_customers(self, customers):
        """Insert customer data into PostgreSQL"""
        conn = self.connect_to_database()
        cursor = conn.cursor()
        
        try:
            for customer in customers:
                cursor.execute("""
                    INSERT INTO customers (customer_name, email, phone, address, city, state, zip_code, registration_date)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    customer['customer_name'],
                    customer['email'],
                    customer['phone'],
                    customer['address'],
                    customer['city'],
                    customer['state'],
                    customer['zip_code'],
                    customer['registration_date']
                ))
            
            conn.commit()
            logger.info(f"Successfully inserted {len(customers)} new customers")
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Failed to insert customers: {e}")
            raise
        finally:
            cursor.close()
            conn.close()

    def insert_sales(self, sales):
        """Insert sales data into PostgreSQL"""
        conn = self.connect_to_database()
        cursor = conn.cursor()
        
        try:
            for sale in sales:
                cursor.execute("""
                    INSERT INTO sales (customer_id, product_name, category, sale_date, quantity, unit_price, total_amount, region, sales_rep)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    sale['customer_id'],
                    sale['product_name'],
                    sale['category'],
                    sale['sale_date'],
                    sale['quantity'],
                    sale['unit_price'],
                    sale['total_amount'],
                    sale['region'],
                    sale['sales_rep']
                ))
            
            conn.commit()
            logger.info(f"Successfully inserted {len(sales)} new sales records")
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Failed to insert sales: {e}")
            raise
        finally:
            cursor.close()
            conn.close()

    def get_existing_customer_ids(self):
        """Get existing customer IDs from database"""
        conn = self.connect_to_database()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT customer_id FROM customers")
            customer_ids = [row[0] for row in cursor.fetchall()]
            logger.info(f"Found {len(customer_ids)} existing customers")
            return customer_ids
            
        except Exception as e:
            logger.error(f"Failed to get customer IDs: {e}")
            raise
        finally:
            cursor.close()
            conn.close()

    def generate_and_insert_data(self, num_customers=20, num_sales=100):
        """Main method to generate and insert sample data"""
        logger.info("Starting data generation process...")
        
        try:
            # Generate new customers
            logger.info("Generating customer data...")
            new_customers = self.generate_customer_data(num_customers)
            self.insert_customers(new_customers)
            
            # Get all customer IDs (existing + new)
            all_customer_ids = self.get_existing_customer_ids()
            
            # Generate sales data
            logger.info("Generating sales data...")
            new_sales = self.generate_sales_data(num_sales, all_customer_ids)
            self.insert_sales(new_sales)
            
            logger.info("Data generation completed successfully!")
            return {
                'customers_added': len(new_customers),
                'sales_added': len(new_sales),
                'total_customers': len(all_customer_ids)
            }
            
        except Exception as e:
            logger.error(f"Data generation failed: {e}")
            raise

def main():
    """Main function for command-line execution"""
    try:
        generator = SampleDataGenerator()
        
        # Generate data with default parameters
        result = generator.generate_and_insert_data(
            num_customers=20,  # Add 20 new customers
            num_sales=100      # Add 100 new sales records
        )
        
        print(f"Data generation completed successfully!")
        print(f"Customers added: {result['customers_added']}")
        print(f"Sales records added: {result['sales_added']}")
        print(f"Total customers in database: {result['total_customers']}")
        
        # Exit with success code for Airflow
        sys.exit(0)
        
    except Exception as e:
        logger.error(f"Data generation failed: {e}")
        print(f"Error: {e}")
        # Exit with error code for Airflow
        sys.exit(1)

if __name__ == "__main__":
    main() 