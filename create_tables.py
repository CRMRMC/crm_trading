from app import app, db

print("Création des tables...")

with app.app_context():
    db.create_all()
    print("✅ Tables créées avec succès")