import pandas as pd
import duckdb
import os

# Configuration
RAW_DIR = 'data/raw'
DB_PATH = 'warehouse/ecommerce.db'
os.makedirs('warehouse', exist_ok=True)

def extract():
    print("EXTRACT: Reading CSV files...")
    customers = pd.read_csv(os.path.join(RAW_DIR, 'customers.csv'))
    products = pd.read_csv(os.path.join(RAW_DIR, 'products.csv'))
    orders = pd.read_csv(os.path.join(RAW_DIR, 'orders.csv'))
    order_items = pd.read_csv(os.path.join(RAW_DIR, 'order_items.csv'))
    return customers, products, orders, order_items

def transform(customers, products, orders, order_items):
    print("TRANSFORM: Applying transformations...")
    
    # 1. Type adjustment
    customers['signup_date'] = pd.to_datetime(customers['signup_date'])
    orders['order_date'] = pd.to_datetime(orders['order_date'])
    
    # 2. Null handling (Faker data usually doesn't have nulls, but for safety:)
    customers = customers.dropna()
    products = products.dropna()
    orders = orders.dropna()
    order_items = order_items.dropna()
    
    # 3. Calculation: Total value per item
    order_items['total_item_value'] = order_items['quantity'] * order_items['unit_price']
    
    # 4. Joins
    # Join items with products to get category
    it_prod = order_items.merge(products, on='product_id', how='left')
    
    # Join with orders to get customer_id and date
    it_prod_ord = it_prod.merge(orders, on='order_id', how='left')
    
    # Join with customers to get location
    consolidated = it_prod_ord.merge(customers, on='customer_id', how='left')
    
    return customers, products, orders, order_items, consolidated

def load(customers, products, orders, order_items, consolidated):
    print(f"LOAD: Loading data into {DB_PATH}...")
    conn = duckdb.connect(DB_PATH)
    
    # Create layers
    # Raw Layer
    conn.execute("CREATE TABLE IF NOT EXISTS raw_customers AS SELECT * FROM customers")
    conn.execute("CREATE TABLE IF NOT EXISTS raw_products AS SELECT * FROM products")
    conn.execute("CREATE TABLE IF NOT EXISTS raw_orders AS SELECT * FROM orders")
    conn.execute("CREATE TABLE IF NOT EXISTS raw_order_items AS SELECT * FROM order_items")
    
    # Treated Layer (Tabela tratada)
    # We'll save the individual dataframes which have types adjusted
    conn.execute("DROP TABLE IF EXISTS treated_customers")
    conn.register('df_customers', customers)
    conn.execute("CREATE TABLE treated_customers AS SELECT * FROM df_customers")
    
    conn.execute("DROP TABLE IF EXISTS treated_orders")
    conn.register('df_orders', orders)
    conn.execute("CREATE TABLE treated_orders AS SELECT * FROM df_orders")
    
    conn.execute("DROP TABLE IF EXISTS treated_order_items")
    conn.register('df_order_items', order_items)
    conn.execute("CREATE TABLE treated_order_items AS SELECT * FROM df_order_items")
    
    # Analytical Layer (Tabela analítica final)
    conn.execute("DROP TABLE IF EXISTS analytical_consolidated")
    conn.register('df_consolidated', consolidated)
    conn.execute("CREATE TABLE analytical_consolidated AS SELECT * FROM df_consolidated")
    
    conn.close()
    print("Load complete!")

if __name__ == "__main__":
    cust, prod, ord, items = extract()
    cust_t, prod_t, ord_t, items_t, consolidated = transform(cust, prod, ord, items)
    load(cust_t, prod_t, ord_t, items_t, consolidated)
    print("ETL Pipeline finished successfully!")
