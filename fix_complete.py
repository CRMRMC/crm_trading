from app import app, db
from werkzeug.security import generate_password_hash
from database import User
import sqlite3

print("=" * 50)
print("🔧 CRÉATION COMPLÈTE DE LA BASE")
print("=" * 50)

with app.app_context():
    # 1. Créer TOUTES les tables d'abord
    print("📋 Création des tables...")
    db.create_all()
    print("✅ Tables créées avec succès")
    
# On sort du contexte pour la modification directe de SQLite
# 2. Maintenant que les tables existent, ajouter la colonne
print("📋 Ajout de la colonne permission...")
conn = sqlite3.connect('crm_trading.db')
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE users ADD COLUMN can_create_orders INTEGER DEFAULT 0")
    conn.commit()
    print("✅ Colonne can_create_orders ajoutée")
except Exception as e:
    if "duplicate" in str(e).lower():
        print("✅ Colonne déjà présente")
    else:
        print(f"⚠️ {e}")

conn.close()

# 3. Recréer le contexte pour la suite
with app.app_context():
    # 4. Créer le compte admin s'il n'existe pas
    print("📋 Vérification du compte admin...")
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            password_hash=generate_password_hash('admin123'),
            role='admin',
            first_name='Admin',
            last_name='Principal',
            email='admin@crm.com',
            phone='0123456789',
            status='Libre'
        )
        db.session.add(admin)
        db.session.commit()
        print("✅ Compte admin créé")
    else:
        print("✅ Compte admin existe déjà")
    
    # 5. Donner la permission à tous les employés existants (optionnel)
    print("📋 Mise à jour des permissions...")
    User.query.filter_by(role='employee').update({'can_create_orders': False})
    db.session.commit()
    print("✅ Tous les employés ont maintenant la permission par défaut (vous pouvez la modifier)")
    
    print("=" * 50)
    print("✅ BASE DE DONNÉES PRÊTE !")
    print("=" * 50)
    print("📝 ADMIN : admin / admin123")
    print("📝 Pour donner la permission à un employé :")
    print("   1. Allez dans Employés")
    print("   2. Modifiez l'employé")
    print("   3. Cochez la case 'Permettre de créer des commandes'")
    print("=" * 50)