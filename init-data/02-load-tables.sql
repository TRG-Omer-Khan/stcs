-- Connect to the specific database before creating tables
\c testdb

CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    customer_name VARCHAR(100),
    email VARCHAR(100),
    phone VARCHAR(20),
    address TEXT,
    city VARCHAR(50),
    state VARCHAR(50),
    zip_code VARCHAR(10),
    registration_date DATE
);

INSERT INTO customers (customer_name, email, phone, address, city, state, zip_code, registration_date) VALUES
('Tech Corp', 'contact@techcorp.com', '555-0101', '123 Tech Ave', 'San Francisco', 'CA', '94102', '2023-06-15'),
('Office Solutions', 'info@officesolutions.com', '555-0202', '456 Business Blvd', 'New York', 'NY', '10001', '2023-07-20'),
('StartUp Inc', 'hello@startup.com', '555-0303', '789 Innovation St', 'Austin', 'TX', '73301', '2023-08-10'),
('Enterprise Ltd', 'sales@enterprise.com', '555-0404', '321 Corporate Dr', 'Chicago', 'IL', '60601', '2023-09-05');

-- Sample sales data
CREATE TABLE sales (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(customer_id),
    product_name VARCHAR(100),
    category VARCHAR(50),
    sale_date DATE,
    quantity INTEGER,
    unit_price DECIMAL(10,2),
    total_amount DECIMAL(12,2),
    region VARCHAR(50),
    sales_rep VARCHAR(100)
);

INSERT INTO sales (customer_id, product_name, category, sale_date, quantity, unit_price, total_amount, region, sales_rep) VALUES
(1, 'Laptop Pro', 'Electronics', '2024-01-15', 2, 1200.00, 2400.00, 'North', 'John Smith'),
(2, 'Wireless Mouse', 'Electronics', '2024-01-16', 5, 25.00, 125.00, 'North', 'John Smith'),
(3, 'Office Chair', 'Furniture', '2024-01-17', 3, 150.00, 450.00, 'South', 'Jane Doe'),
(4, 'Standing Desk', 'Furniture', '2024-01-18', 1, 300.00, 300.00, 'South', 'Jane Doe'),
(1, 'Smartphone', 'Electronics', '2024-01-19', 4, 800.00, 3200.00, 'East', 'Bob Wilson'),
(2, 'Tablet', 'Electronics', '2024-01-20', 2, 400.00, 800.00, 'West', 'Alice Brown'),
(3, 'Conference Table', 'Furniture', '2024-01-21', 1, 500.00, 500.00, 'North', 'John Smith'),
(4, 'Headphones', 'Electronics', '2024-01-22', 8, 50.00, 400.00, 'East', 'Bob Wilson');

