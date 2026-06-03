from app import app, db
from database import Product

with app.app_context():
    # Créer la table products
    db.create_all()
    print("✅ Table 'products' créée avec succès")
    
    # Vérifier que la table existe
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()
    print(f"Tables dans la base: {tables}")