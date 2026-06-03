from app import app, db
from werkzeug.security import generate_password_hash
from database import User, Client, Supplier, Order

with app.app_context():
    # Supprimer toutes les tables
    db.drop_all()
    
    # Recréer toutes les tables
    db.create_all()
    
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
    
    # Créer un client de test
    client1 = Client(
        first_name='Jean',
        last_name='Dupont',
        company='Dupont SARL',
        phone='0612345678',
        email='jean@dupont.com',
        address='1 rue de Paris, 75001 Paris',
        notes='Client important'
    )
    db.session.add(client1)
    
    # Créer un employé de test
    employee1 = User(
        username='employe1',
        password_hash=generate_password_hash('test123'),
        role='employee',
        first_name='Marie',
        last_name='Martin',
        email='marie@crm.com',
        phone='0698765432',
        status='Libre'
    )
    db.session.add(employee1)
    
    # Créer un fournisseur de test
    supplier1 = Supplier(
        name='Fournisseur Test',
        contact_phone='0147258369',
        email='contact@fournisseur.com',
        address='10 rue du Commerce, 69000 Lyon',
        internal_notes='Délai de livraison 5 jours',
        created_by_id=1
    )
    db.session.add(supplier1)
    
    # Créer une commande de test
    from datetime import datetime
    order1 = Order(
        order_number=f"{datetime.now().strftime('%Y-%m-%d')}-001",
        client_id=1,
        employee_id=2,
        created_by=1,
        order_text='Commande de test - 100 unités de produit XYZ',
        status='Nouvelle commande'
    )
    db.session.add(order1)
    
    db.session.commit()
    
    print("=" * 50)
    print("✅ BASE DE DONNÉES RÉINITIALISÉE AVEC SUCCÈS !")
    print("=" * 50)
    print("Comptes créés :")
    print("  👤 Admin : admin / admin123")
    print("  👤 Employé : employe1 / test123")
    print("  📋 Client test : Jean Dupont")
    print("  📦 Commande test : 1 commande")
    print("  🏭 Fournisseur test : 1 fournisseur")
    print("=" * 50)