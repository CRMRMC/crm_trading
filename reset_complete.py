from app import app, db
from werkzeug.security import generate_password_hash
from database import User

print("🔧 Réinitialisation de la base de données...")

with app.app_context():
    # Supprimer toutes les tables
    db.drop_all()
    print("✅ Anciennes tables supprimées")
    
    # Recréer toutes les tables
    db.create_all()
    print("✅ Nouvelles tables créées")
    
    # Créer l'admin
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
    
    print("=" * 50)
    print("✅ Base de données recréée avec succès !")
    print("=" * 50)
    print("📝 Compte admin :")
    print("   👤 Nom d'utilisateur : admin")
    print("   🔑 Mot de passe : admin123")
    print("=" * 50)