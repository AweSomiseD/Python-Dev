import sqlite3
from contextlib import contextmanager
import time
import os

DB_NAME = "pizzeria_lab.db"

@contextmanager
def get_connection():
    """Get database connection with proper handling"""
    conn = None
    try:
        # Delete old database if corrupted
        if os.path.exists(DB_NAME):
            try:
                conn = sqlite3.connect(DB_NAME, timeout=15, isolation_level=None)
                conn.execute("PRAGMA journal_mode=DELETE")
                conn.execute("PRAGMA synchronous=NORMAL")
            except:
                conn = None
        else:
            conn = sqlite3.connect(DB_NAME, timeout=15)
            conn.execute("PRAGMA journal_mode=DELETE")
            conn.execute("PRAGMA synchronous=NORMAL")
        
        if conn is None:
            # Force recreate database
            if os.path.exists(DB_NAME):
                os.remove(DB_NAME)
            conn = sqlite3.connect(DB_NAME, timeout=15)
            conn.execute("PRAGMA journal_mode=DELETE")
            conn.execute("PRAGMA synchronous=NORMAL")
        
        yield conn
        conn.commit()
    except Exception as e:
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()

# ================= TABLES =================
def create_tables():
    with get_connection() as conn:
        cur = conn.cursor()
        
        cur.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            category TEXT
        )
        """)
        
        cur.execute("""
        CREATE TABLE IF NOT EXISTS prices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            variant TEXT,
            price REAL,
            UNIQUE(product_id, variant)
        )
        """)
        
        cur.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            quantity INTEGER DEFAULT 0,
            low_stock_threshold INTEGER DEFAULT 10,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id),
            UNIQUE(product_id)
        )
        """)
        
        cur.execute("""
        CREATE TABLE IF NOT EXISTS pizza_inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            size TEXT,
            quantity INTEGER DEFAULT 0,
            low_stock_threshold INTEGER DEFAULT 5,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id),
            UNIQUE(product_id, size)
        )
        """)
        
        cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            total REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        cur.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            item_name TEXT,
            price REAL,
            quantity INTEGER DEFAULT 1
        )
        """)
        
        cur.execute("""
        CREATE TABLE IF NOT EXISTS deals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price REAL
        )
        """)
        
        cur.execute("""
        CREATE TABLE IF NOT EXISTS deal_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            deal_id INTEGER,
            product_name TEXT,
            qty INTEGER
        )
        """)

# ================= PRODUCTS =================
def add_product(name, category, initial_stock=0):
    with get_connection() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO products (name, category) VALUES (?, ?)",
            (name, category)
        )
        pid = get_product_id_by_name(name)
        if pid:
            if category in ["Pizza", "Special"]:
                for size in ["S", "M", "L", "XL"]:
                    conn.execute("""
                        INSERT OR IGNORE INTO pizza_inventory (product_id, size, quantity)
                        VALUES (?, ?, ?)
                    """, (pid, size, initial_stock))
            else:
                conn.execute("""
                    INSERT OR IGNORE INTO inventory (product_id, quantity)
                    VALUES (?, ?)
                """, (pid, initial_stock))

def get_all_products():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT p.id, p.name, p.category
            FROM products p
            ORDER BY p.name
        """)
        return cur.fetchall()

def get_products_by_category(category):
    with get_connection() as conn:
        cur = conn.cursor()
        if category in ["Pizza", "Special"]:
            cur.execute("""
                SELECT DISTINCT p.id, p.name
                FROM products p
                WHERE p.category=?
                ORDER BY p.name
            """, (category,))
        else:
            cur.execute("""
                SELECT p.id, p.name, COALESCE(i.quantity, 0) as stock
                FROM products p
                LEFT JOIN inventory i ON p.id = i.product_id
                WHERE p.category=?
                ORDER BY p.name
            """, (category,))
        return cur.fetchall()

def get_product_id_by_name(name):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id FROM products WHERE name=?", (name,))
        row = cur.fetchone()
        return row[0] if row else None

def delete_product(name):
    with get_connection() as conn:
        pid = get_product_id_by_name(name)
        if pid:
            conn.execute("DELETE FROM inventory WHERE product_id=?", (pid,))
            conn.execute("DELETE FROM pizza_inventory WHERE product_id=?", (pid,))
        conn.execute("DELETE FROM products WHERE name=?", (name,))

# ================= INVENTORY FUNCTIONS =================
def update_stock(product_name, quantity_change, size=None):
    """Update stock - single operation, no lock issues"""
    try:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT id, category FROM products WHERE name=?", (product_name,))
            result = cur.fetchone()
            if result:
                pid, category = result
                
                if category in ["Pizza", "Special"] and size:
                    # Check if exists
                    cur.execute("SELECT quantity FROM pizza_inventory WHERE product_id=? AND size=?", (pid, size))
                    existing = cur.fetchone()
                    
                    if existing:
                        new_qty = existing[0] + quantity_change
                        if new_qty < 0:
                            new_qty = 0
                        cur.execute("UPDATE pizza_inventory SET quantity=?, last_updated=CURRENT_TIMESTAMP WHERE product_id=? AND size=?", 
                                   (new_qty, pid, size))
                    else:
                        new_qty = quantity_change if quantity_change > 0 else 0
                        cur.execute("INSERT INTO pizza_inventory (product_id, size, quantity) VALUES (?, ?, ?)", 
                                   (pid, size, new_qty))
                else:
                    # Check if exists
                    cur.execute("SELECT quantity FROM inventory WHERE product_id=?", (pid,))
                    existing = cur.fetchone()
                    
                    if existing:
                        new_qty = existing[0] + quantity_change
                        if new_qty < 0:
                            new_qty = 0
                        cur.execute("UPDATE inventory SET quantity=?, last_updated=CURRENT_TIMESTAMP WHERE product_id=?", 
                                   (new_qty, pid))
                    else:
                        new_qty = quantity_change if quantity_change > 0 else 0
                        cur.execute("INSERT INTO inventory (product_id, quantity) VALUES (?, ?)", (pid, new_qty))
                return True
    except Exception as e:
        print(f"Stock update error: {e}")
    return False

def get_stock(product_name, size=None):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, category FROM products WHERE name=?", (product_name,))
        result = cur.fetchone()
        if result:
            pid, category = result
            
            if category in ["Pizza", "Special"] and size:
                cur.execute("""
                    SELECT quantity FROM pizza_inventory 
                    WHERE product_id=? AND size=?
                """, (pid, size))
                row = cur.fetchone()
                return row[0] if row else 0
            else:
                cur.execute("""
                    SELECT quantity FROM inventory WHERE product_id=?
                """, (pid,))
                row = cur.fetchone()
                return row[0] if row else 0
    return 0

def set_stock(product_name, new_quantity, size=None):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, category FROM products WHERE name=?", (product_name,))
        result = cur.fetchone()
        if result:
            pid, category = result
            
            if category in ["Pizza", "Special"] and size:
                conn.execute("""
                    INSERT INTO pizza_inventory (product_id, size, quantity)
                    VALUES (?, ?, ?)
                    ON CONFLICT(product_id, size)
                    DO UPDATE SET quantity=excluded.quantity, last_updated=CURRENT_TIMESTAMP
                """, (pid, size, new_quantity))
            else:
                conn.execute("""
                    INSERT INTO inventory (product_id, quantity)
                    VALUES (?, ?)
                    ON CONFLICT(product_id)
                    DO UPDATE SET quantity=excluded.quantity, last_updated=CURRENT_TIMESTAMP
                """, (pid, new_quantity))
            return True
    return False

def get_all_inventory():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT p.id, p.name, p.category, 
                   COALESCE(i.quantity, 0) as stock,
                   COALESCE(i.low_stock_threshold, 10) as threshold,
                   i.last_updated
            FROM products p
            LEFT JOIN inventory i ON p.id = i.product_id
            WHERE p.category NOT IN ('Pizza', 'Special')
            ORDER BY p.name
        """)
        regular_items = cur.fetchall()
        
        cur.execute("""
            SELECT p.id, p.name, p.category,
                   pi.size, pi.quantity, pi.low_stock_threshold
            FROM products p
            JOIN pizza_inventory pi ON p.id = pi.product_id
            WHERE p.category IN ('Pizza', 'Special')
            ORDER BY p.name, pi.size
        """)
        pizza_items = cur.fetchall()
        
        return regular_items, pizza_items

def get_low_stock_products(threshold=10):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT p.name, p.category, i.quantity
            FROM inventory i
            JOIN products p ON p.id = i.product_id
            WHERE i.quantity <= ?
            ORDER BY i.quantity ASC
        """, (threshold,))
        regular_low = cur.fetchall()
        
        cur.execute("""
            SELECT p.name, p.category, pi.size, pi.quantity
            FROM pizza_inventory pi
            JOIN products p ON p.id = pi.product_id
            WHERE pi.quantity <= ?
            ORDER BY pi.quantity ASC
        """, (threshold,))
        pizza_low = cur.fetchall()
        
        return regular_low, pizza_low

# ================= PRICES =================
def set_price(product_id, variant, price):
    with get_connection() as conn:
        conn.execute("""
        INSERT INTO prices (product_id, variant, price)
        VALUES (?, ?, ?)
        ON CONFLICT(product_id, variant)
        DO UPDATE SET price=excluded.price
        """, (product_id, variant, price))

def get_price(product_name, variant):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
        SELECT p.price
        FROM prices p
        JOIN products pr ON pr.id = p.product_id
        WHERE pr.name=? AND p.variant=?
        """, (product_name, variant))
        row = cur.fetchone()
        return row[0] if row else 0

# ================= DEALS =================
def create_deal(name, price):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("INSERT INTO deals (name, price) VALUES (?, ?)", (name, price))
        return cur.lastrowid

def add_deal_item(deal_id, product_name, qty):
    with get_connection() as conn:
        conn.execute("""
        INSERT INTO deal_items (deal_id, product_name, qty)
        VALUES (?, ?, ?)
        """, (deal_id, product_name, qty))

def get_all_deals():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, name, price FROM deals")
        return cur.fetchall()

# ================= SEED DEFAULT DATA =================
def seed_default_data():
    with get_connection() as conn:
        cur = conn.cursor()
        
        cur.execute("SELECT COUNT(*) FROM products")
        count = cur.fetchone()[0]
        
        if count == 0:
            # Pizzas with stock per size
            pizzas = {
                "Chicken Fajita": {"S": 20, "M": 30, "L": 25, "XL": 15},
                "Chicken Tikka": {"S": 18, "M": 28, "L": 22, "XL": 12},
                "Chicken BBQ": {"S": 22, "M": 32, "L": 28, "XL": 18},
                "Veggie": {"S": 15, "M": 20, "L": 15, "XL": 10},
                "Cheese": {"S": 25, "M": 35, "L": 30, "XL": 20},
                "Supreme Pizza": {"S": 12, "M": 18, "L": 15, "XL": 8},
                "Special Chicken Fajita": {"S": 10, "M": 15, "L": 12, "XL": 8},
                "Special Chicken Tikka": {"S": 10, "M": 15, "L": 12, "XL": 8},
                "Special BBQ": {"S": 10, "M": 15, "L": 12, "XL": 8},
                "Supreme Special": {"S": 8, "M": 12, "L": 10, "XL": 6}
            }
            
            for pizza_name, sizes in pizzas.items():
                category = "Pizza" if "Special" not in pizza_name else "Special"
                cur.execute("INSERT INTO products (name, category) VALUES (?, ?)", (pizza_name, category))
                pid = cur.lastrowid
                for size, qty in sizes.items():
                    cur.execute("INSERT INTO pizza_inventory (product_id, size, quantity) VALUES (?, ?, ?)", (pid, size, qty))
            
            # Regular items
            regular_items = {
                "Zinger Burger": 100, "Chicken Burger": 80, "Cheese Burger": 90, "Beef Burger": 70,
                "Small Fries": 200, "Medium Fries": 180, "Large Fries": 150,
                "Garlic Bread": 120, "Coleslaw": 100, "Onion Rings": 110, "Chicken Wings": 90,
                "Mozzarella Sticks": 80, "Potato Wedges": 100,
                "Chicken Shawarma": 60, "Beef Shawarma": 50, "Special Shawarma": 40, 
                "Garlic Shawarma": 55, "Spicy Shawarma": 45,
                "Plain Paratha": 150, "Egg Paratha": 120, "Chicken Paratha": 100, "Cheese Paratha": 110,
                "Aloo Paratha": 130, "Keema Paratha": 90,
                "Chicken Wrap": 70, "Beef Wrap": 60, "Fajita Wrap": 65, "Veggie Wrap": 80,
                "Grilled Chicken Wrap": 55, "Spicy Mayo Wrap": 60,
                "Coca Cola": 500, "Pepsi": 500, "Sprite": 500, "7Up": 500, "Fanta": 500, 
                "Mineral Water": 300, "Ice Tea": 200, "Mountain Dew": 400, "Sting": 400
            }
            
            for item_name, qty in regular_items.items():
                if "Burger" in item_name:
                    cat = "Burger"
                elif "Fries" in item_name:
                    cat = "Fries"
                elif item_name in ["Garlic Bread", "Coleslaw", "Onion Rings", "Chicken Wings", "Mozzarella Sticks", "Potato Wedges"]:
                    cat = "Side"
                elif "Shawarma" in item_name:
                    cat = "Shawarma"
                elif "Paratha" in item_name:
                    cat = "Paratha"
                elif "Wrap" in item_name:
                    cat = "Wraps"
                else:
                    cat = "Cold Drinks"
                
                cur.execute("INSERT INTO products (name, category) VALUES (?, ?)", (item_name, cat))
                pid = cur.lastrowid
                cur.execute("INSERT INTO inventory (product_id, quantity) VALUES (?, ?)", (pid, qty))
            
            # Set pizza prices
            pizza_prices = {
                "Chicken Fajita": {"S": 500, "M": 750, "L": 1000, "XL": 1250},
                "Chicken Tikka": {"S": 550, "M": 800, "L": 1050, "XL": 1300},
                "Chicken BBQ": {"S": 520, "M": 780, "L": 1020, "XL": 1280},
                "Veggie": {"S": 400, "M": 600, "L": 800, "XL": 1000},
                "Cheese": {"S": 450, "M": 650, "L": 850, "XL": 1050},
                "Supreme Pizza": {"S": 600, "M": 850, "L": 1100, "XL": 1350},
                "Special Chicken Fajita": {"S": 650, "M": 900, "L": 1150, "XL": 1400},
                "Special Chicken Tikka": {"S": 700, "M": 950, "L": 1200, "XL": 1450},
                "Special BBQ": {"S": 680, "M": 930, "L": 1180, "XL": 1430},
                "Supreme Special": {"S": 750, "M": 1000, "L": 1250, "XL": 1500}
            }
            
            for pizza_name, sizes in pizza_prices.items():
                cur.execute("SELECT id FROM products WHERE name=?", (pizza_name,))
                pid = cur.fetchone()[0]
                for size, price in sizes.items():
                    cur.execute("INSERT INTO prices (product_id, variant, price) VALUES (?, ?, ?)", (pid, size, price))
            
            # Set regular item prices
            regular_prices = {
                "Zinger Burger": 350, "Chicken Burger": 250, "Cheese Burger": 300, "Beef Burger": 400,
                "Small Fries": 150, "Medium Fries": 200, "Large Fries": 250,
                "Garlic Bread": 180, "Coleslaw": 120, "Onion Rings": 200, "Chicken Wings": 350,
                "Mozzarella Sticks": 280, "Potato Wedges": 220,
                "Chicken Shawarma": 250, "Beef Shawarma": 300, "Special Shawarma": 350, 
                "Garlic Shawarma": 280, "Spicy Shawarma": 270,
                "Plain Paratha": 80, "Egg Paratha": 150, "Chicken Paratha": 200, "Cheese Paratha": 180,
                "Aloo Paratha": 120, "Keema Paratha": 220,
                "Chicken Wrap": 250, "Beef Wrap": 300, "Fajita Wrap": 280, "Veggie Wrap": 200,
                "Grilled Chicken Wrap": 320, "Spicy Mayo Wrap": 270,
                "Coca Cola": 60, "Pepsi": 60, "Sprite": 60, "7Up": 60, "Fanta": 60, 
                "Mineral Water": 50, "Ice Tea": 80, "Mountain Dew": 70, "Sting": 70
            }
            
            for item_name, item_price in regular_prices.items():
                cur.execute("SELECT id FROM products WHERE name=?", (item_name,))
                result = cur.fetchone()
                if result:
                    pid = result[0]
                    cur.execute("INSERT INTO prices (product_id, variant, price) VALUES (?, ?, ?)", (pid, "Regular", item_price))
            
            # Deals
            cur.execute("INSERT INTO deals (name, price) VALUES (?, ?)", ("🍕 Pizza + Drink Deal", 1200))
            deal_id = cur.lastrowid
            cur.execute("INSERT INTO deal_items (deal_id, product_name, qty) VALUES (?, ?, ?)", (deal_id, "Chicken Fajita (M)", 1))
            cur.execute("INSERT INTO deal_items (deal_id, product_name, qty) VALUES (?, ?, ?)", (deal_id, "Coca Cola", 2))
            
            cur.execute("INSERT INTO deals (name, price) VALUES (?, ?)", ("👨‍👩‍👧‍👦 Family Deal", 2500))
            deal_id = cur.lastrowid
            cur.execute("INSERT INTO deal_items (deal_id, product_name, qty) VALUES (?, ?, ?)", (deal_id, "Large Pizza", 2))
            cur.execute("INSERT INTO deal_items (deal_id, product_name, qty) VALUES (?, ?, ?)", (deal_id, "Medium Fries", 2))
            cur.execute("INSERT INTO deal_items (deal_id, product_name, qty) VALUES (?, ?, ?)", (deal_id, "Coca Cola", 4))
            
            cur.execute("INSERT INTO deals (name, price) VALUES (?, ?)", ("🌯 Shawarma Meal", 450))
            deal_id = cur.lastrowid
            cur.execute("INSERT INTO deal_items (deal_id, product_name, qty) VALUES (?, ?, ?)", (deal_id, "Chicken Shawarma", 2))
            cur.execute("INSERT INTO deal_items (deal_id, product_name, qty) VALUES (?, ?, ?)", (deal_id, "Small Fries", 1))
            cur.execute("INSERT INTO deal_items (deal_id, product_name, qty) VALUES (?, ?, ?)", (deal_id, "Pepsi", 2))
            
            print("✅ Database seeded successfully!")