from app import app, db
from werkzeug.security import generate_password_hash
from database import User

with app.app_context():
    # Créer toutes les tables
    db.create_all()
    
    # Vérifier si admin existe déjà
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
    
    print("✅ Base de données initialisée avec succès !")
    print("📝 Connectez-vous avec : admin / admin123")