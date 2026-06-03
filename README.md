# 🚀 CRM Trading - REALMAC

[![Flask](https://img.shields.io/badge/Flask-2.3-blue.svg)](https://flask.palletsprojects.com/)
[![SQLite](https://img.shields.io/badge/SQLite-3-green.svg)](https://sqlite.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Système de gestion de relation client (CRM) pour société de trading avec gestion complète des commandes, produits, fournisseurs et droits utilisateurs.

## ✨ Fonctionnalités

- ✅ **Gestion des commandes** avec numéro automatique (YYYY-MM-DD-XXX)
- ✅ **Gestion des produits** liés aux fournisseurs
- ✅ **Gestion des fournisseurs, clients et employés**
- ✅ **Upload de fichiers** (images, PDF)
- ✅ **Proformats** avec génération automatique de référence
- ✅ **Commentaires et historique des statuts** (immuable)
- ✅ **Système de permissions** (Admin / Employee / Create Orders)
- ✅ **Interface responsive** avec Bootstrap 5
- ✅ **Multi-langue** (Français / Anglais)
- ✅ **Logo personnalisable**

## 👥 Gestion des droits

| Rôle | Droits |
|------|--------|
| **Admin** | Création, modification, suppression sur tous les éléments |
| **Employee** | Lecture seule globale + commentaires |
| **Employee+** | Peut créer des commandes (permission activable) |

## 🛠️ Technologies utilisées

- **Backend** : Flask 2.3, SQLAlchemy
- **Base de données** : SQLite
- **Frontend** : Bootstrap 5, Jinja2
- **Authentification** : Flask-Login

## 📦 Installation

### Prérequis
- Python 3.8+
- Git

### Étapes d'installation

```bash
# 1. Cloner le dépôt
git clone https://github.com/CRMRMC/crm_trading.git
cd crm_trading

# 2. Créer un environnement virtuel
python -m venv venv

# 3. Activer l'environnement virtuel
# Windows :
venv\Scripts\activate
# Mac/Linux :
source venv/bin/activate

# 4. Installer les dépendances
pip install -r requirements.txt

# 5. Initialiser la base de données
python init_complete.py

# 6. Lancer l'application
python app.py