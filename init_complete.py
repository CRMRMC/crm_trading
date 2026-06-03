from app import app, db
from werkzeug.security import generate_password_hash
from database import User
import sqlite3

print("=" * 50)
print("🔧 INITIALISATION COMPLÈTE DU CRM")
print("=" * 50)

with app.app_context():
    # 1. Créer toutes les tables
    print("📋 Création des tables...")
    db.create_all()
    print("✅ Tables créées")
    
    # 2. Vérifier si la colonne can_create_orders existe et l'ajouter si besoin
    print("📋 Configuration de la colonne permission...")
    conn = sqlite3.connect('crm_trading.db')
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(users)")
    columns = [col[1] for col in cursor.fetchall()]
    
    if 'can_create_orders' not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN can_create_orders INTEGER DEFAULT 0")
        conn.commit()
        print("✅ Colonne can_create_orders ajoutée")
    else:
        print("✅ Colonne can_create_orders existe déjà")
    conn.close()
    
    # 3. Créer l'utilisateur admin
    print("📋 Création du compte administrateur...")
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
    
    print("=" * 50)
    print("✅ INITIALISATION TERMINÉE AVEC SUCCÈS !")
    print("=" * 50)
    print("📝 COMPTE ADMIN :")
    print("   👤 Nom d'utilisateur : admin")
    print("   🔑 Mot de passe : admin123")
    print("=" * 50)
    print("🚀 Vous pouvez maintenant lancer : python app.py")