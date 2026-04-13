import pandas as pd
from faker import Faker
import random
import os
from datetime import datetime, timedelta

# Initialize Faker
fake = Faker(['pt_BR'])
Faker.seed(42)
random.seed(42)

# Configuration
DATA_DIR = 'data/raw'
os.makedirs(DATA_DIR, exist_ok=True)

NUM_CUSTOMERS = 3000
NUM_PRODUCTS = 300
NUM_ORDERS = 10000
NUM_ORDER_ITEMS = 20000

def generate_customers():
    print(f"Generating {NUM_CUSTOMERS} customers...")
    customers = []
    for i in range(1, NUM_CUSTOMERS + 1):
        customers.append({
            'customer_id': i,
            'customer_name': fake.name(),
            'city': fake.city(),
            'state': fake.state_abbr(),
            'signup_date': fake.date_between(start_date='-2y', end_date='today')
        })
    df = pd.DataFrame(customers)
    df.to_csv(os.path.join(DATA_DIR, 'customers.csv'), index=False)
    return df

def generate_products():
    print(f"Generating {NUM_PRODUCTS} products...")
    categories = ['Electronics', 'Books', 'Clothing', 'Home', 'Health', 'Toys']
    products = []
    for i in range(1, NUM_PRODUCTS + 1):
        products.append({
            'product_id': i,
            'product_name': f"Product {i} - {fake.word().capitalize()}",
            'category': random.choice(categories),
            'price': round(random.uniform(10.0, 500.0), 2)
        })
    df = pd.DataFrame(products)
    df.to_csv(os.path.join(DATA_DIR, 'products.csv'), index=False)
    return df

def generate_orders(customer_ids):
    print(f"Generating {NUM_ORDERS} orders...")
    orders = []
    statuses = ['delivered', 'shipped', 'processing', 'cancelled', 'invoiced']
    for i in range(1, NUM_ORDERS + 1):
        orders.append({
            'order_id': i,
            'customer_id': random.choice(customer_ids),
            'order_date': fake.date_time_between(start_date='-1y', end_date='now'),
            'status': random.choice(statuses)
        })
    df = pd.DataFrame(orders)
    df.to_csv(os.path.join(DATA_DIR, 'orders.csv'), index=False)
    return df

def generate_order_items(order_ids, product_df):
    print(f"Generating {NUM_ORDER_ITEMS} order items...")
    items = []
    product_prices = product_df.set_index('product_id')['price'].to_dict()
    product_ids = list(product_prices.keys())
    
    # Ensure every order has at least one item
    for order_id in order_ids:
        items.append({
            'order_item_id': len(items) + 1,
            'order_id': order_id,
            'product_id': random.choice(product_ids),
            'quantity': random.randint(1, 5),
            'unit_price': 0 # Will fill later
        })
    
    # Fill remaining items
    while len(items) < NUM_ORDER_ITEMS:
        items.append({
            'order_item_id': len(items) + 1,
            'order_id': random.choice(order_ids),
            'product_id': random.choice(product_ids),
            'quantity': random.randint(1, 5),
            'unit_price': 0
        })
    
    # Map prices
    for item in items:
        item['unit_price'] = product_prices[item['product_id']]
        
    df = pd.DataFrame(items)
    df.to_csv(os.path.join(DATA_DIR, 'order_items.csv'), index=False)
    return df

if __name__ == "__main__":
    customers_df = generate_customers()
    products_df = generate_products()
    orders_df = generate_orders(customers_df['customer_id'].tolist())
    order_items_df = generate_order_items(orders_df['order_id'].tolist(), products_df)
    print("Data generation complete!")
