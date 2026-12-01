#!/usr/bin/env python3
"""Generate realistic e-commerce dataset for SQL practice tool."""

import random
import os
from datetime import datetime, timedelta

random.seed(42)  # Reproducible

# --- Configuration ---
NUM_CUSTOMERS = 500
NUM_PRODUCTS = 200
NUM_ORDERS = 5000
# Average items per order (Poisson-ish)
AVG_ITEMS_PER_ORDER = 3
NUM_REVIEWS = 3000

# --- Reference Data ---
FIRST_NAMES = ['James','Mary','John','Patricia','Robert','Jennifer','Michael','Linda',
               'William','Elizabeth','David','Barbara','Richard','Susan','Joseph','Jessica',
               'Thomas','Sarah','Charles','Karen','Christopher','Nancy','Daniel','Lisa',
               'Matthew','Betty','Anthony','Margaret','Mark','Sandra','Donald','Ashley',
               'Steven','Kimberly','Paul','Emily','Andrew','Donna','Joshua','Michelle',
               'Kenneth','Carol','Kevin','Amanda','Brian','Dorothy','George','Melissa',
               'Timothy','Deborah','Ronald','Stephanie','Edward','Rebecca','Jason','Sharon',
               'Jeffrey','Laura','Ryan','Cynthia','Jacob','Kathleen','Gary','Amy',
               'Nicholas','Angela','Eric','Shirley','Jonathan','Anna','Stephen','Brenda',
               'Larry','Pamela','Justin','Emma','Scott','Nicole','Brandon','Helen',
               'Benjamin','Samantha','Samuel','Katherine','Gregory','Christine','Frank','Debra']

LAST_NAMES = ['Smith','Johnson','Williams','Brown','Jones','Garcia','Miller','Davis',
              'Rodriguez','Martinez','Hernandez','Lopez','Gonzalez','Wilson','Anderson',
              'Thomas','Taylor','Moore','Jackson','Martin','Lee','Perez','Thompson',
              'White','Harris','Sanchez','Clark','Ramirez','Lewis','Robinson','Walker',
              'Young','Allen','King','Wright','Scott','Torres','Nguyen','Hill','Flores',
              'Green','Adams','Nelson','Baker','Hall','Rivera','Campbell','Mitchell',
              'Carter','Roberts','Gomez','Phillips','Evans','Turner','Diaz','Parker',
              'Cruz','Edwards','Collins','Reyes','Stewart','Morris','Morales','Murphy',
              'Cook','Rogers','Gutierrez','Ortiz','Morgan','Cooper','Peterson','Bailey',
              'Reed','Kelly','Howard','Ramos','Kim','Cox','Ward','Richardson','Watson',
              'Brooks','Chavez','Wood','James','Bennett','Gray','Mendoza','Ruiz','Hughes',
              'Price','Alvarez','Castillo','Sanders','Patel','Myers','Long','Ross']

COUNTRIES = ['US', 'UK', 'Canada', 'Germany', 'Australia', 'France', 'Japan', 'Brazil', 'India', 'Spain']
COUNTRY_WEIGHTS = [0.45, 0.12, 0.10, 0.08, 0.06, 0.05, 0.04, 0.04, 0.03, 0.03]

SEGMENTS = ['Enterprise', 'SMB', 'Startup', 'Individual']
SEGMENT_WEIGHTS = [0.10, 0.30, 0.25, 0.35]

CATEGORIES = {
    'Electronics': ['Phones', 'Laptops', 'Tablets', 'Accessories', 'Audio'],
    'Clothing': ['Men', 'Women', 'Kids', 'Shoes', 'Accessories'],
    'Home & Garden': ['Furniture', 'Decor', 'Kitchen', 'Bedding', 'Tools'],
    'Sports': ['Fitness', 'Outdoor', 'Team Sports', 'Water Sports', 'Winter'],
    'Books': ['Fiction', 'Non-Fiction', 'Technical', 'Children', 'Comics'],
    'Beauty': ['Skincare', 'Makeup', 'Haircare', 'Fragrance', 'Tools'],
}

SUPPLIERS = ['Acme Corp', 'GlobalSupply Inc', 'PrimeGoods Ltd', 'FastShip Co',
             'QualityFirst', 'ValueMart', 'TechSource', 'HomeBase Supply']

ORDER_STATUSES = ['completed', 'completed', 'completed', 'completed', 'shipped',
                  'shipped', 'processing', 'cancelled', 'refunded']
SHIPPING_METHODS = ['Standard', 'Express', 'Overnight', 'Pickup']

REVIEW_TEXTS = [
    'Great product, fast shipping!',
    'Exactly as described. Very happy.',
    'Good value for money.',
    'Decent quality, would buy again.',
    'Not bad, but could be better.',
    'Disappointed with the quality.',
    'Excellent! Exceeded expectations.',
    'Average product, nothing special.',
    'Works well for the price.',
    'Would recommend to others.',
    'Arrived damaged, had to return.',
    'Perfect for my needs.',
    'Good but overpriced.',
    'Love it! Will buy more.',
    'Okay product, slow delivery.',
]

SEGMENT_ORDER_WEIGHT = {'Enterprise': 4.0, 'SMB': 2.0, 'Startup': 1.5, 'Individual': 1.0}

# --- Generate Customers ---
customers = []
for i in range(1, NUM_CUSTOMERS + 1):
    first = random.choice(FIRST_NAMES)
    last = random.choice(LAST_NAMES)
    segment = random.choices(SEGMENTS, weights=SEGMENT_WEIGHTS, k=1)[0]
    signup = datetime(2022, 1, 1) + timedelta(days=random.randint(0, 730))
    customers.append({
        'customer_id': i,
        'first_name': first,
        'last_name': last,
        'email': f"{first.lower()}.{last.lower()}{i}@example.com",
        'signup_date': signup.strftime('%Y-%m-%d'),
        'country': random.choices(COUNTRIES, weights=COUNTRY_WEIGHTS, k=1)[0],
        'segment': segment,
    })

# --- Generate Products ---
products = []
product_id = 1
for category, subcategories in CATEGORIES.items():
    for sub in subcategories:
        for _ in range(NUM_PRODUCTS // (len(CATEGORIES) * 5) + 1):
            if product_id > NUM_PRODUCTS:
                break
            base_price = round(random.uniform(5, 500), 2)
            cost = round(base_price * random.uniform(0.3, 0.7), 2)
            products.append({
                'product_id': product_id,
                'product_name': f"{random.choice(['Pro', 'Ultra', 'Basic', 'Premium', 'Lite'])} {sub} {random.choice(['V2', 'Plus', 'Max', 'Mini', ''])}".strip(),
                'category': category,
                'subcategory': sub,
                'price': base_price,
                'cost': cost,
                'supplier': random.choice(SUPPLIERS),
            })
            product_id += 1
# Pad if needed
while len(products) < NUM_PRODUCTS:
    cat = random.choice(list(CATEGORIES.keys()))
    sub = random.choice(CATEGORIES[cat])
    base_price = round(random.uniform(5, 500), 2)
    products.append({
        'product_id': len(products) + 1,
        'product_name': f"{random.choice(['Pro', 'Ultra', 'Basic', 'Premium', 'Lite'])} {sub} {random.choice(['V2', 'Plus', 'Max', 'Mini', ''])}".strip(),
        'category': cat,
        'subcategory': sub,
        'price': base_price,
        'cost': round(base_price * random.uniform(0.3, 0.7), 2),
        'supplier': random.choice(SUPPLIERS),
    })

# --- Generate Orders (Pareto: top 20% customers get 80% of orders) ---
# Weight customers by segment
customer_weights = [SEGMENT_ORDER_WEIGHT[c['segment']] for c in customers]
# Boost top 20% of customers (by weight) to create Pareto
sorted_indices = sorted(range(len(customers)), key=lambda i: customer_weights[i], reverse=True)
top_20_pct = int(len(customers) * 0.2)
for i in sorted_indices[:top_20_pct]:
    customer_weights[i] *= 4.0

orders = []
for i in range(1, NUM_ORDERS + 1):
    cust = random.choices(customers, weights=customer_weights, k=1)[0]
    order_date = datetime(2023, 1, 1) + timedelta(days=random.randint(0, 730))
    status = random.choice(ORDER_STATUSES)
    # Cancelled orders have lower amounts
    if status == 'cancelled':
        total = round(random.uniform(10, 100), 2)
    else:
        total = round(random.uniform(15, 800), 2)
    orders.append({
        'order_id': i,
        'customer_id': cust['customer_id'],
        'order_date': order_date.strftime('%Y-%m-%d'),
        'status': status,
        'shipping_method': random.choice(SHIPPING_METHODS),
        'total_amount': total,
    })

# --- Generate Order Items ---
order_items = []
item_id = 1
for order in orders:
    # Skip cancelled orders (no items) ~ sometimes
    if order['status'] == 'cancelled' and random.random() < 0.5:
        continue
    num_items = max(1, int(random.gauss(AVG_ITEMS_PER_ORDER, 1.5)))
    num_items = min(num_items, 8)
    used_products = set()
    for _ in range(num_items):
        prod = random.choice(products)
        if prod['product_id'] in used_products:
            continue
        used_products.add(prod['product_id'])
        qty = random.choices([1, 1, 1, 2, 2, 3, 5], weights=[40, 20, 15, 10, 8, 5, 2], k=1)[0]
        discount = random.choices([0, 0, 0, 5, 10, 15, 20], weights=[40, 20, 15, 10, 8, 5, 2], k=1)[0]
        order_items.append({
            'item_id': item_id,
            'order_id': order['order_id'],
            'product_id': prod['product_id'],
            'quantity': qty,
            'unit_price': prod['price'],
            'discount_pct': discount,
        })
        item_id += 1

# --- Generate Reviews ---
reviews = []
review_id = 1
# Only completed orders' customers can review
completed_orders = [o for o in orders if o['status'] == 'completed']
reviewed_pairs = set()
for _ in range(NUM_REVIEWS):
    order = random.choice(completed_orders)
    # Find a product from that order
    items = [oi for oi in order_items if oi['order_id'] == order['order_id']]
    if not items:
        continue
    item = random.choice(items)
    pair = (item['product_id'], order['customer_id'])
    if pair in reviewed_pairs:
        continue
    reviewed_pairs.add(pair)
    rating = random.choices([1, 2, 3, 4, 5], weights=[5, 8, 15, 35, 37], k=1)[0]
    review_date = datetime.strptime(order['order_date'], '%Y-%m-%d') + timedelta(days=random.randint(1, 30))
    # Ensure review date doesn't exceed today
    if review_date > datetime(2025, 1, 1):
        review_date = datetime(2025, 1, 1)
    reviews.append({
        'review_id': review_id,
        'product_id': item['product_id'],
        'customer_id': order['customer_id'],
        'rating': rating,
        'review_text': random.choice(REVIEW_TEXTS),
        'review_date': review_date.strftime('%Y-%m-%d'),
    })
    review_id += 1
    if review_id > NUM_REVIEWS:
        break

# --- Edge cases: some NULL values ---
# 5% of customers have NULL email
for c in random.sample(customers, int(NUM_CUSTOMERS * 0.05)):
    c['email'] = None
# 10% of products have NULL supplier
for p in random.sample(products, int(NUM_PRODUCTS * 0.10)):
    p['supplier'] = None
# Some orders have NULL shipping_method
for o in random.sample(orders, int(NUM_ORDERS * 0.03)):
    o['shipping_method'] = None

# --- Write SQL file ---
output_path = os.path.join(os.path.dirname(__file__), 'data', 'ecommerce.sql')
os.makedirs(os.path.dirname(output_path), exist_ok=True)

def sql_val(v):
    if v is None:
        return 'NULL'
    if isinstance(v, str):
        return "'" + v.replace("'", "''") + "'"
    return str(v)

lines = []
lines.append("-- E-Commerce Dataset for SQL Practice")
lines.append("-- Generated by generate_data.py")
lines.append("-- Tables: customers, products, orders, order_items, reviews")
lines.append("")

# CREATE TABLE statements
lines.append("""CREATE TABLE customers (
  customer_id INTEGER PRIMARY KEY,
  first_name TEXT NOT NULL,
  last_name TEXT NOT NULL,
  email TEXT,
  signup_date TEXT,
  country TEXT,
  segment TEXT
);""")

lines.append("""CREATE TABLE products (
  product_id INTEGER PRIMARY KEY,
  product_name TEXT NOT NULL,
  category TEXT,
  subcategory TEXT,
  price REAL,
  cost REAL,
  supplier TEXT
);""")

lines.append("""CREATE TABLE orders (
  order_id INTEGER PRIMARY KEY,
  customer_id INTEGER REFERENCES customers(customer_id),
  order_date TEXT,
  status TEXT,
  shipping_method TEXT,
  total_amount REAL
);""")

lines.append("""CREATE TABLE order_items (
  item_id INTEGER PRIMARY KEY,
  order_id INTEGER REFERENCES orders(order_id),
  product_id INTEGER REFERENCES products(product_id),
  quantity INTEGER,
  unit_price REAL,
  discount_pct REAL
);""")

lines.append("""CREATE TABLE reviews (
  review_id INTEGER PRIMARY KEY,
  product_id INTEGER REFERENCES products(product_id),
  customer_id INTEGER REFERENCES customers(customer_id),
  rating INTEGER,
  review_text TEXT,
  review_date TEXT
);""")

lines.append("")

# INSERT statements
lines.append("-- Customers")
for c in customers:
    lines.append(f"INSERT INTO customers (customer_id, first_name, last_name, email, signup_date, country, segment) VALUES "
                 f"({c['customer_id']}, {sql_val(c['first_name'])}, {sql_val(c['last_name'])}, {sql_val(c['email'])}, "
                 f"{sql_val(c['signup_date'])}, {sql_val(c['country'])}, {sql_val(c['segment'])});")

lines.append("")
lines.append("-- Products")
for p in products:
    lines.append(f"INSERT INTO products (product_id, product_name, category, subcategory, price, cost, supplier) VALUES "
                 f"({p['product_id']}, {sql_val(p['product_name'])}, {sql_val(p['category'])}, {sql_val(p['subcategory'])}, "
                 f"{p['price']}, {p['cost']}, {sql_val(p['supplier'])});")

lines.append("")
lines.append("-- Orders")
for o in orders:
    lines.append(f"INSERT INTO orders (order_id, customer_id, order_date, status, shipping_method, total_amount) VALUES "
                 f"({o['order_id']}, {o['customer_id']}, {sql_val(o['order_date'])}, {sql_val(o['status'])}, "
                 f"{sql_val(o['shipping_method'])}, {o['total_amount']});")

lines.append("")
lines.append("-- Order Items")
for oi in order_items:
    lines.append(f"INSERT INTO order_items (item_id, order_id, product_id, quantity, unit_price, discount_pct) VALUES "
                 f"({oi['item_id']}, {oi['order_id']}, {oi['product_id']}, {oi['quantity']}, "
                 f"{oi['unit_price']}, {oi['discount_pct']});")

lines.append("")
lines.append("-- Reviews")
for r in reviews:
    lines.append(f"INSERT INTO reviews (review_id, product_id, customer_id, rating, review_text, review_date) VALUES "
                 f"({r['review_id']}, {r['product_id']}, {r['customer_id']}, {r['rating']}, "
                 f"{sql_val(r['review_text'])}, {sql_val(r['review_date'])});")

with open(output_path, 'w') as f:
    f.write('\n'.join(lines) + '\n')

# Stats
print(f"Generated:")
print(f"  Customers: {len(customers)}")
print(f"  Products: {len(products)}")
print(f"  Orders: {len(orders)}")
print(f"  Order Items: {len(order_items)}")
print(f"  Reviews: {len(reviews)}")
print(f"  File size: {os.path.getsize(output_path) / 1024:.1f} KB")
print(f"  Output: {output_path}")

# Some customers have no orders (for LEFT JOIN challenges)
customers_with_orders = set(o['customer_id'] for o in orders)
no_order_customers = [c for c in customers if c['customer_id'] not in customers_with_orders]
print(f"  Customers with no orders: {len(no_order_customers)}")

# Products with no reviews
products_with_reviews = set(r['product_id'] for r in reviews)
no_review_products = [p for p in products if p['product_id'] not in products_with_reviews]
print(f"  Products with no reviews: {len(no_review_products)}")