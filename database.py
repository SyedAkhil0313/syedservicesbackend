import sqlite3
import hashlib
import random
import string
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "orders.db")
try:
    with open(DB_PATH, 'a'):
        pass
except (IOError, PermissionError, OSError):
    DB_PATH = "/tmp/orders.db"

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def generate_order_code():
    digits = ''.join(random.choices(string.digits, k=5))
    return f"AKH-{digits}"

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_code TEXT UNIQUE NOT NULL,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            appliance_type TEXT NOT NULL,
            service_type TEXT NOT NULL,
            address TEXT NOT NULL,
            preferred_date TEXT,
            preferred_time TEXT,
            notes TEXT,
            status TEXT DEFAULT 'Pending',
            admin_notes TEXT DEFAULT '',
            estimated_cost REAL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create admin_users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Check if default admin exists
    cursor.execute("SELECT * FROM admin_users WHERE username = 'admin'")
    if not cursor.fetchone():
        default_pass = hash_password("admin123")
        cursor.execute(
            "INSERT INTO admin_users (username, password_hash) VALUES (?, ?)",
            ('admin', default_pass)
        )
    
    conn.commit()
    conn.close()

def create_order(data):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    order_code = generate_order_code()
    # Ensure code uniqueness
    while True:
        cursor.execute("SELECT id FROM orders WHERE order_code = ?", (order_code,))
        if not cursor.fetchone():
            break
        order_code = generate_order_code()
        
    cursor.execute('''
        INSERT INTO orders (
            order_code, customer_name, phone, email, appliance_type,
            service_type, address, preferred_date, preferred_time, notes, status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending')
    ''', (
        order_code,
        data.get('customer_name', '').strip(),
        data.get('phone', '').strip(),
        data.get('email', '').strip(),
        data.get('appliance_type', 'Water Purifier').strip(),
        data.get('service_type', 'Repair').strip(),
        data.get('address', '').strip(),
        data.get('preferred_date', '').strip(),
        data.get('preferred_time', '').strip(),
        data.get('notes', '').strip()
    ))
    
    conn.commit()
    order_id = cursor.lastrowid
    
    cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
    order = dict(cursor.fetchone())
    conn.close()
    return order

def get_orders(status=None, appliance=None, search=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM orders WHERE 1=1"
    params = []
    
    if status and status != 'All':
        query += " AND status = ?"
        params.append(status)
        
    if appliance and appliance != 'All':
        query += " AND appliance_type = ?"
        params.append(appliance)
        
    if search:
        query += " AND (customer_name LIKE ? OR phone LIKE ? OR order_code LIKE ?)"
        search_param = f"%{search.strip()}%"
        params.extend([search_param, search_param, search_param])
        
    query += " ORDER BY id DESC"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    orders = [dict(row) for row in rows]
    conn.close()
    return orders

def get_order_by_code_or_phone(query_str):
    conn = get_db_connection()
    cursor = conn.cursor()
    query_str = query_str.strip()
    
    cursor.execute('''
        SELECT * FROM orders 
        WHERE order_code = ? OR phone = ? 
        ORDER BY id DESC
    ''', (query_str, query_str))
    
    rows = cursor.fetchall()
    orders = [dict(row) for row in rows]
    conn.close()
    return orders

def update_order_status(order_id, status, admin_notes="", estimated_cost=0.0):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE orders 
        SET status = ?, admin_notes = ?, estimated_cost = ?
        WHERE id = ?
    ''', (status, admin_notes, estimated_cost, order_id))
    
    conn.commit()
    cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
    row = cursor.fetchone()
    order = dict(row) if row else None
    conn.close()
    return order

def delete_order(order_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM orders WHERE id = ?", (order_id,))
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0

def verify_admin(username, password):
    conn = get_db_connection()
    cursor = conn.cursor()
    pass_hash = hash_password(password)
    
    cursor.execute(
        "SELECT * FROM admin_users WHERE username = ? AND password_hash = ?",
        (username, pass_hash)
    )
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def get_stats():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM orders")
    total_orders = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM orders WHERE status = 'Pending'")
    pending_orders = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM orders WHERE status = 'In Progress'")
    in_progress_orders = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM orders WHERE status = 'Completed'")
    completed_orders = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM orders WHERE appliance_type = 'Water Purifier'")
    water_purifier_orders = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM orders WHERE appliance_type = 'Air Conditioner'")
    ac_orders = cursor.fetchone()[0]
    
    cursor.execute("SELECT SUM(estimated_cost) FROM orders WHERE status = 'Completed'")
    val = cursor.fetchone()[0]
    total_revenue = val if val else 0.0

    conn.close()
    return {
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "in_progress_orders": in_progress_orders,
        "completed_orders": completed_orders,
        "water_purifier_orders": water_purifier_orders,
        "ac_orders": ac_orders,
        "total_revenue": total_revenue
    }
