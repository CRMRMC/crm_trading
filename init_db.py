from app import app, db
from werkzeug.security import generate_password_hash
from database import User

with app.app_context():
    db.drop_all()
    db.create_all()
    
    admin = User(
        username='admin',
        password_hash=generate_password_hash('admin123'),
        role='admin',
        first_name='Administrateur',
        last_name='Principal',
        email='admin@crm-trading.com',
        phone='0123456789',
        status='Libre'
    )
    
    db.session.add(admin)
    db.session.commit()
    
    print("=" * 50)
    print("✅ Base de données initialisée avec succès!")
    print("=" * 50)
    print("📝 Compte administrateur par défaut :")
    print("   👤 Nom d'utilisateur : admin")
    print("   🔑 Mot de passe : admin123")
    print("=" * 50)
