import sqlite3

print("🔧 Ajout de la colonne can_create_orders...")

# Connexion directe à SQLite (sans passer par SQLAlchemy)
conn = sqlite3.connect('crm_trading.db')
cursor = conn.cursor()

# Vérifier les colonnes existantes
cursor.execute("PRAGMA table_info(users)")
colonnes = cursor.fetchall()
noms_colonnes = [col[1] for col in colonnes]

print(f"Colonnes actuelles : {noms_colonnes}")

# Ajouter la colonne si elle n'existe pas
if 'can_create_orders' not in noms_colonnes:
    cursor.execute('ALTER TABLE users ADD COLUMN can_create_orders INTEGER DEFAULT 0')
    conn.commit()
    print("✅ Colonne 'can_create_orders' ajoutée avec succès !")
else:
    print("✅ La colonne 'can_create_orders' existe déjà !")

# Vérifier les utilisateurs
cursor.execute("SELECT id, username, can_create_orders FROM users")
utilisateurs = cursor.fetchall()

print(f"\n📋 Vos {len(utilisateurs)} utilisateurs :")
for user in utilisateurs:
    print(f"   - ID: {user[0]}, Nom: {user[1]}, Peut créer commandes: {bool(user[2])}")

conn.close()
print("\n✅ Vos données sont intactes !")
print("\n👉 Redémarrez l'application : python app.py")