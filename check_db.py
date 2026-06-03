import sqlite3

conn = sqlite3.connect('crm_trading.db')
cursor = conn.cursor()

# Lister les tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

if tables:
    print("📋 Tables trouvées :")
    for table in tables:
        print(f"   - {table[0]}")
else:
    print("❌ Aucune table trouvée")

conn.close()