import sqlite3

print("🔧 Création manuelle des tables...")

conn = sqlite3.connect('crm_trading.db')
cursor = conn.cursor()

# Créer la table users
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL,
    first_name TEXT,
    last_name TEXT,
    email TEXT,
    phone TEXT,
    status TEXT DEFAULT 'Libre',
    can_create_orders INTEGER DEFAULT 0
)
''')

# Créer la table clients
cursor.execute('''
CREATE TABLE IF NOT EXISTS clients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    company TEXT,
    phone TEXT,
    email TEXT,
    address TEXT,
    notes TEXT
)
''')

# Créer la table suppliers
cursor.execute('''
CREATE TABLE IF NOT EXISTS suppliers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    contact_phone TEXT,
    email TEXT,
    address TEXT,
    internal_notes TEXT,
    created_by_id INTEGER
)
''')

# Créer la table orders
cursor.execute('''
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_number TEXT UNIQUE NOT NULL,
    client_id INTEGER NOT NULL,
    employee_id INTEGER NOT NULL,
    created_by INTEGER NOT NULL,
    creation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    order_text TEXT NOT NULL,
    status TEXT DEFAULT 'Nouvelle commande'
)
''')

# Créer les autres tables
cursor.execute('''
CREATE TABLE IF NOT EXISTS order_attachments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    filename TEXT NOT NULL,
    filepath TEXT NOT NULL,
    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    file_type TEXT
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS order_status_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    changed_by INTEGER NOT NULL,
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    old_status TEXT NOT NULL,
    new_status TEXT NOT NULL
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    author_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    content TEXT NOT NULL
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS proformats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reference TEXT UNIQUE NOT NULL,
    order_id INTEGER NOT NULL,
    supplier_id INTEGER NOT NULL,
    filename TEXT NOT NULL,
    filepath TEXT NOT NULL,
    creation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

print("✅ Toutes les tables créées avec succès !")

# Créer l'utilisateur admin
import hashlib

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

cursor.execute("SELECT * FROM users WHERE username = 'admin'")
if not cursor.fetchone():
    cursor.execute('''
    INSERT INTO users (username, password_hash, role, first_name, last_name, email, status, can_create_orders)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', ('admin', hash_password('admin123'), 'admin', 'Admin', 'Principal', 'admin@crm.com', 'Libre', 1))
    print("✅ Compte admin créé (admin/admin123)")
else:
    print("✅ Compte admin existe déjà")

conn.commit()
conn.close()

print("=" * 50)
print("✅ BASE DE DONNÉES PRÊTE !")
print("=" * 50)
print("📝 ADMIN : admin / admin123")
print("🚀 Lancez : python app.py")