from app import app, db

with app.app_context():
    # Créer toutes les tables manquantes
    db.create_all()
    print("✅ Table 'products' créée avec succès !")
    
    # Vérifier
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    print("Tables existantes:", inspector.get_table_names())