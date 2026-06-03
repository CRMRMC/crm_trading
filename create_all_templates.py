import os

# Créer le dossier templates s'il n'existe pas
os.makedirs('templates', exist_ok=True)

# ==================== base.html ====================
with open('templates/base.html', 'w', encoding='utf-8') as f:
    f.write('''<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CRM Trading</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <style>
        .sidebar { min-height: 100vh; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
        .sidebar .nav-link { color: white; padding: 10px 20px; margin: 5px 0; border-radius: 5px; transition: all 0.3s; }
        .sidebar .nav-link:hover { background: rgba(255,255,255,0.2); transform: translateX(5px); }
        .sidebar .nav-link.active { background: rgba(255,255,255,0.3); }
        .main-content { padding: 20px; }
        .status-badge { padding: 5px 10px; border-radius: 20px; font-size: 12px; font-weight: bold; }
        .status-Nouvelle { background: #ffc107; color: #000; }
        .status-En { background: #17a2b8; color: #fff; }
        .status-Attente { background: #fd7e14; color: #fff; }
        .status-Proformat { background: #6f42c1; color: #fff; }
        .status-Validée { background: #28a745; color: #fff; }
        .status-Terminée { background: #20c997; color: #fff; }
        .status-Annulée { background: #dc3545; color: #fff; }
    </style>
</head>
<body>
    {% if current_user.is_authenticated %}
    <div class="container-fluid">
        <div class="row">
            <nav class="col-md-2 d-md-block sidebar p-0">
                <div class="position-sticky">
                    <div class="p-3 text-white text-center">
                        <h4>CRM Trading</h4>
                        <small>Bienvenue, {{ current_user.first_name }}</small>
                    </div>
                    <ul class="nav flex-column">
                        <li><a class="nav-link" href="{{ url_for('dashboard') }}"><i class="fas fa-tachometer-alt"></i> Dashboard</a></li>
                        <li><a class="nav-link" href="{{ url_for('orders') }}"><i class="fas fa-shopping-cart"></i> Commandes</a></li>
                        <li><a class="nav-link" href="{{ url_for('proformats') }}"><i class="fas fa-file-pdf"></i> Proformats</a></li>
                        <li><a class="nav-link" href="{{ url_for('suppliers') }}"><i class="fas fa-truck"></i> Fournisseurs</a></li>
                        {% if current_user.role == 'admin' %}
                        <li><a class="nav-link" href="{{ url_for('clients') }}"><i class="fas fa-users"></i> Clients</a></li>
                        <li><a class="nav-link" href="{{ url_for('employees') }}"><i class="fas fa-user-tie"></i> Employés</a></li>
                        <li><a class="nav-link" href="{{ url_for('add_order') }}"><i class="fas fa-plus-circle"></i> Nouvelle Commande</a></li>
                        {% endif %}
                        <li class="mt-5"><a class="nav-link" href="{{ url_for('logout') }}"><i class="fas fa-sign-out-alt"></i> Déconnexion</a></li>
                    </ul>
                </div>
            </nav>
            <main class="col-md-10 ms-sm-auto px-md-4 main-content">
                {% with messages = get_flashed_messages() %}
                    {% if messages %}
                        {% for message in messages %}
                            <div class="alert alert-info alert-dismissible fade show">{{ message }}<button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>
                        {% endfor %}
                    {% endif %}
                {% endwith %}
                {% block content %}{% endblock %}
            </main>
        </div>
    </div>
    {% else %}
        {% block login_content %}{% endblock %}
    {% endif %}
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
''')

# ==================== login.html ====================
with open('templates/login.html', 'w', encoding='utf-8') as f:
    f.write('''{% extends "base.html" %}
{% block login_content %}
<div class="container mt-5">
    <div class="row justify-content-center">
        <div class="col-md-4">
            <div class="card shadow">
                <div class="card-header bg-primary text-white text-center"><h4>CRM Trading</h4></div>
                <div class="card-body">
                    <form method="POST">
                        <div class="mb-3"><label>Nom d'utilisateur</label><input type="text" name="username" class="form-control" required autofocus></div>
                        <div class="mb-3"><label>Mot de passe</label><input type="password" name="password" class="form-control" required></div>
                        <button type="submit" class="btn btn-primary w-100">Se connecter</button>
                    </form>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

# ==================== dashboard.html ====================
with open('templates/dashboard.html', 'w', encoding='utf-8') as f:
    f.write('''{% extends "base.html" %}
{% block content %}
<h2>Dashboard</h2>
<div class="row mt-4">
    <div class="col-md-3"><div class="card text-white bg-primary"><div class="card-body"><h5>Total Commandes</h5><h2>{{ total_orders }}</h2></div></div></div>
    <div class="col-md-3"><div class="card text-white bg-warning"><div class="card-body"><h5>Commandes en cours</h5><h2>{{ pending_orders }}</h2></div></div></div>
    <div class="col-md-3"><div class="card text-white bg-success"><div class="card-body"><h5>Clients</h5><h2>{{ clients_count }}</h2></div></div></div>
    {% if current_user.role == 'admin' %}<div class="col-md-3"><div class="card text-white bg-info"><div class="card-body"><h5>Employés</h5><h2>{{ employees_count }}</h2></div></div></div>{% endif %}
</div>
<h3 class="mt-4">Dernières commandes</h3>
<table class="table table-striped">
    <thead><tr><th>N° Commande</th><th>Client</th><th>Assigné à</th><th>Statut</th><th>Date</th></tr></thead>
    <tbody>{% for order in orders %}
        <tr><td><a href="{{ url_for('order_detail', id=order.id) }}">{{ order.order_number }}</a></td><td>{{ order.client.first_name }} {{ order.client.last_name }}</td><td>{{ order.assigned_employee.first_name }}</td><td><span class="status-badge status-{{ order.status.split()[0] }}">{{ order.status }}</span></td><td>{{ order.creation_date.strftime('%Y-%m-%d') }}</td></tr>
    {% endfor %}</tbody>
</table>
{% endblock %}
''')

# ==================== clients.html ====================
with open('templates/clients.html', 'w', encoding='utf-8') as f:
    f.write('''{% extends "base.html" %}
{% block content %}
<h2>Clients <a href="{{ url_for('add_client') }}" class="btn btn-primary float-end">+ Ajouter client</a></h2>
<table class="table table-striped mt-3">
    <thead><tr><th>Nom</th><th>Prénom</th><th>Société</th><th>Téléphone</th><th>Email</th><th>Actions</th></tr></thead>
    <tbody>{% for client in clients %}
        <tr><td>{{ client.last_name }}</td><td>{{ client.first_name }}</td><td>{{ client.company }}</td><td>{{ client.phone }}</td><td>{{ client.email }}</td><td><a href="{{ url_for('edit_client', id=client.id) }}" class="btn btn-sm btn-warning">Modifier</a> <a href="{{ url_for('delete_client', id=client.id) }}" class="btn btn-sm btn-danger" onclick="return confirm('Supprimer ?')">Supprimer</a></td></tr>
    {% endfor %}</tbody>
</table>
{% endblock %}
''')

# ==================== client_form.html ====================
with open('templates/client_form.html', 'w', encoding='utf-8') as f:
    f.write('''{% extends "base.html" %}
{% block content %}
<h2>{% if client %}Modifier{% else %}Ajouter{% endif %} un client</h2>
<form method="POST">
    <div class="row"><div class="col-md-6 mb-3"><label>Prénom</label><input type="text" name="first_name" class="form-control" value="{{ client.first_name if client else '' }}" required></div>
    <div class="col-md-6 mb-3"><label>Nom</label><input type="text" name="last_name" class="form-control" value="{{ client.last_name if client else '' }}" required></div></div>
    <div class="mb-3"><label>Société</label><input type="text" name="company" class="form-control" value="{{ client.company if client else '' }}"></div>
    <div class="row"><div class="col-md-6 mb-3"><label>Téléphone</label><input type="text" name="phone" class="form-control" value="{{ client.phone if client else '' }}"></div>
    <div class="col-md-6 mb-3"><label>Email</label><input type="email" name="email" class="form-control" value="{{ client.email if client else '' }}"></div></div>
    <div class="mb-3"><label>Adresse</label><textarea name="address" class="form-control">{{ client.address if client else '' }}</textarea></div>
    <div class="mb-3"><label>Notes</label><textarea name="notes" class="form-control">{{ client.notes if client else '' }}</textarea></div>
    <button type="submit" class="btn btn-success">Enregistrer</button> <a href="{{ url_for('clients') }}" class="btn btn-secondary">Annuler</a>
</form>
{% endblock %}
''')

# ==================== employees.html ====================
with open('templates/employees.html', 'w', encoding='utf-8') as f:
    f.write('''{% extends "base.html" %}
{% block content %}
<h2>Employés <a href="{{ url_for('add_employee') }}" class="btn btn-primary float-end">+ Ajouter employé</a></h2>
<table class="table table-striped mt-3">
    <thead><tr><th>Nom</th><th>Prénom</th><th>Email</th><th>Téléphone</th><th>Statut</th><th>Actions</th></tr></thead>
    <tbody>{% for emp in employees %}
        <tr><td>{{ emp.last_name }}</td><td>{{ emp.first_name }}</td><td>{{ emp.email }}</td><td>{{ emp.phone }}</td><td>{{ emp.status }}</td><td><a href="{{ url_for('edit_employee', id=emp.id) }}" class="btn btn-sm btn-warning">Modifier</a> <a href="{{ url_for('delete_employee', id=emp.id) }}" class="btn btn-sm btn-danger" onclick="return confirm('Supprimer ?')">Supprimer</a></td></tr>
    {% endfor %}</tbody>
</table>
{% endblock %}
''')

# ==================== employee_form.html ====================
with open('templates/employee_form.html', 'w', encoding='utf-8') as f:
    f.write('''{% extends "base.html" %}
{% block content %}
<h2>{% if employee %}Modifier{% else %}Ajouter{% endif %} un employé</h2>
<form method="POST">
    <div class="row"><div class="col-md-6 mb-3"><label>Prénom</label><input type="text" name="first_name" class="form-control" value="{{ employee.first_name if employee else '' }}" required></div>
    <div class="col-md-6 mb-3"><label>Nom</label><input type="text" name="last_name" class="form-control" value="{{ employee.last_name if employee else '' }}" required></div></div>
    <div class="mb-3"><label>Nom d'utilisateur</label><input type="text" name="username" class="form-control" value="{{ employee.username if employee else '' }}" required></div>
    <div class="mb-3"><label>Mot de passe</label><input type="password" name="password" class="form-control" {% if not employee %}required{% endif %}></div>
    <div class="row"><div class="col-md-6 mb-3"><label>Email</label><input type="email" name="email" class="form-control" value="{{ employee.email if employee else '' }}"></div>
    <div class="col-md-6 mb-3"><label>Téléphone</label><input type="text" name="phone" class="form-control" value="{{ employee.phone if employee else '' }}"></div></div>
    {% if employee %}<div class="mb-3"><label>Statut</label><select name="status" class="form-control"><option value="Libre" {% if employee.status == 'Libre' %}selected{% endif %}>Libre</option><option value="Occupé" {% if employee.status == 'Occupé' %}selected{% endif %}>Occupé</option></select></div>{% endif %}
    <button type="submit" class="btn btn-success">Enregistrer</button> <a href="{{ url_for('employees') }}" class="btn btn-secondary">Annuler</a>
</form>
{% endblock %}
''')

# ==================== suppliers.html ====================
with open('templates/suppliers.html', 'w', encoding='utf-8') as f:
    f.write('''{% extends "base.html" %}
{% block content %}
<h2>Fournisseurs <a href="{{ url_for('add_supplier') }}" class="btn btn-primary float-end">+ Ajouter fournisseur</a></h2>
<table class="table table-striped mt-3">
    <thead><tr><th>Nom</th><th>Contact</th><th>Email</th><th>Adresse</th>{% if can_edit %}<th>Actions</th>{% endif %}</tr></thead>
    <tbody>{% for supplier in suppliers %}
        <tr><td>{{ supplier.name }}</td><td>{{ supplier.contact_phone }}</td><td>{{ supplier.email }}</td><td>{{ supplier.address[:50] }}</td>{% if can_edit %}<td><a href="{{ url_for('edit_supplier', id=supplier.id) }}" class="btn btn-sm btn-warning">Modifier</a> <a href="{{ url_for('delete_supplier', id=supplier.id) }}" class="btn btn-sm btn-danger" onclick="return confirm('Supprimer ?')">Supprimer</a></td>{% endif %}</tr>
    {% endfor %}</tbody>
</table>
{% endblock %}
''')

# ==================== supplier_form.html ====================
with open('templates/supplier_form.html', 'w', encoding='utf-8') as f:
    f.write('''{% extends "base.html" %}
{% block content %}
<h2>{% if supplier %}Modifier{% else %}Ajouter{% endif %} un fournisseur</h2>
<form method="POST">
    <div class="mb-3"><label>Nom</label><input type="text" name="name" class="form-control" value="{{ supplier.name if supplier else '' }}" required></div>
    <div class="mb-3"><label>Téléphone de contact</label><input type="text" name="contact_phone" class="form-control" value="{{ supplier.contact_phone if supplier else '' }}"></div>
    <div class="mb-3"><label>Email</label><input type="email" name="email" class="form-control" value="{{ supplier.email if supplier else '' }}"></div>
    <div class="mb-3"><label>Adresse</label><textarea name="address" class="form-control">{{ supplier.address if supplier else '' }}</textarea></div>
    <div class="mb-3"><label>Notes internes</label><textarea name="internal_notes" class="form-control">{{ supplier.internal_notes if supplier else '' }}</textarea></div>
    <button type="submit" class="btn btn-success">Enregistrer</button> <a href="{{ url_for('suppliers') }}" class="btn btn-secondary">Annuler</a>
</form>
{% endblock %}
''')

# ==================== orders.html ====================
with open('templates/orders.html', 'w', encoding='utf-8') as f:
    f.write('''{% extends "base.html" %}
{% block content %}
<h2>Commandes</h2>
<table class="table table-striped mt-3">
    <thead><tr><th>N° Commande</th><th>Client</th><th>Assigné à</th><th>Statut</th><th>Date</th><th>Actions</th></tr></thead>
    <tbody>{% for order in orders %}
        <tr><td>{{ order.order_number }}</td><td>{{ order.client.first_name }} {{ order.client.last_name }}</td><td>{{ order.assigned_employee.first_name }}</td><td><span class="status-badge status-{{ order.status.split()[0] }}">{{ order.status }}</span></td><td>{{ order.creation_date.strftime('%Y-%m-%d') }}</td><td><a href="{{ url_for('order_detail', id=order.id) }}" class="btn btn-sm btn-info">Voir</a></td></tr>
    {% endfor %}</tbody>
</table>
{% endblock %}
''')

# ==================== order_form.html ====================
with open('templates/order_form.html', 'w', encoding='utf-8') as f:
    f.write('''{% extends "base.html" %}
{% block content %}
<h2>Nouvelle commande</h2>
<form method="POST" enctype="multipart/form-data">
    <div class="mb-3"><label>Client</label><select name="client_id" class="form-control" required>{% for client in clients %}<option value="{{ client.id }}">{{ client.first_name }} {{ client.last_name }} ({{ client.company }})</option>{% endfor %}</select></div>
    <div class="mb-3"><label>Assigner à</label><select name="employee_id" class="form-control">{% for emp in employees %}<option value="{{ emp.id }}">{{ emp.first_name }} {{ emp.last_name }} ({{ emp.status }})</option>{% endfor %}</select></div>
    <div class="mb-3"><input type="checkbox" name="auto_assign"> <label>Auto-assignation (premier employé libre)</label></div>
    <div class="mb-3"><label>Texte de la commande</label><textarea name="order_text" class="form-control" rows="5" required></textarea></div>
    <div class="mb-3"><label>Fichiers joints (images/PDF)</label><input type="file" name="attachments" class="form-control" multiple></div>
    <button type="submit" class="btn btn-success">Créer la commande</button> <a href="{{ url_for('orders') }}" class="btn btn-secondary">Annuler</a>
</form>
{% endblock %}
''')

# ==================== order_detail.html ====================
with open('templates/order_detail.html', 'w', encoding='utf-8') as f:
    f.write('''{% extends "base.html" %}
{% block content %}
<h2>Commande {{ order.order_number }}</h2>
<div class="card mb-3"><div class="card-body">
    <p><strong>Client :</strong> {{ order.client.first_name }} {{ order.client.last_name }}</p>
    <p><strong>Assigné à :</strong> {{ order.assigned_employee.first_name }} {{ order.assigned_employee.last_name }}</p>
    <p><strong>Date :</strong> {{ order.creation_date.strftime('%Y-%m-%d %H:%M') }}</p>
    <p><strong>Statut actuel :</strong> <span class="status-badge status-{{ order.status.split()[0] }}">{{ order.status }}</span></p>
    <p><strong>Texte :</strong><br>{{ order.order_text }}</p>
</div></div>

{% if can_edit_status %}
<div class="card mb-3"><div class="card-body"><h4>Changer le statut</h4>
    <form method="POST" action="{{ url_for('update_order_status', id=order.id) }}">
        <select name="status" class="form-control w-50 d-inline">{% for s in statuses %}<option value="{{ s }}" {% if s == order.status %}selected{% endif %}>{{ s }}</option>{% endfor %}</select>
        <button type="submit" class="btn btn-primary">Mettre à jour</button>
    </form>
</div></div>
{% endif %}

<div class="card mb-3"><div class="card-body"><h4>Historique des statuts</h4>
    <table class="table table-sm">{% for h in order.status_history %}<tr><td>{{ h.changed_at.strftime('%Y-%m-%d %H:%M') }}</td><td>{{ h.changed_by_user.first_name }}</td><td>{{ h.old_status }} → {{ h.new_status }}</td></tr>{% endfor %}</table>
</div></div>

<div class="card mb-3"><div class="card-body"><h4>Commentaires</h4>
    {% for comment in order.comments %}<div class="border-bottom mb-2 pb-2"><strong>{{ comment.author.first_name }}</strong> ({{ comment.created_at.strftime('%Y-%m-%d %H:%M') }}) : {{ comment.content }}</div>{% endfor %}
    <form method="POST" action="{{ url_for('add_comment', id=order.id) }}"><textarea name="content" class="form-control mb-2" rows="2" placeholder="Ajouter un commentaire..."></textarea><button type="submit" class="btn btn-secondary">Ajouter</button></form>
</div></div>

{% if can_add_proformat %}
<div class="card mb-3"><div class="card-body"><h4>Ajouter un proformat</h4>
    <form method="POST" action="{{ url_for('add_proformat', id=order.id) }}" enctype="multipart/form-data">
        <select name="supplier_id" class="form-control mb-2" required>{% for supplier in suppliers %}<option value="{{ supplier.id }}">{{ supplier.name }}</option>{% endfor %}</select>
        <input type="file" name="proformat_file" class="form-control mb-2" accept=".pdf" required>
        <button type="submit" class="btn btn-success">Ajouter proformat</button>
    </form>
</div></div>
{% endif %}

<div class="card"><div class="card-body"><h4>Proformats</h4>
    {% for pf in order.proformats %}<div><a href="{{ url_for('uploaded_file', folder='proformats', filename=pf.filename) }}" target="_blank">{{ pf.reference }}</a> - {{ pf.supplier.name }} - {{ pf.creation_date.strftime('%Y-%m-%d') }}</div>{% endfor %}
</div></div>
<a href="{{ url_for('orders') }}" class="btn btn-secondary mt-3">Retour</a>
{% endblock %}
''')

# ==================== proformats_list.html ====================
with open('templates/proformats_list.html', 'w', encoding='utf-8') as f:
    f.write('''{% extends "base.html" %}
{% block content %}
<h2>Liste des proformats</h2>
<table class="table table-striped mt-3">
    <thead><tr><th>Réf. Proformat</th><th>Commande</th><th>Client</th><th>Fournisseur</th><th>Date</th><th>PDF</th></tr></thead>
    <tbody>{% for pf in proformats %}
        <tr><td>{{ pf.reference }}</td><td>{{ pf.order.order_number }}</td><td>{{ pf.order.client.first_name }} {{ pf.order.client.last_name }}</td><td>{{ pf.supplier.name }}</td><td>{{ pf.creation_date.strftime('%Y-%m-%d') }}</td><td><a href="{{ url_for('uploaded_file', folder='proformats', filename=pf.filename) }}" target="_blank" class="btn btn-sm btn-primary">Voir PDF</a></td></tr>
    {% endfor %}</tbody>
</table>
{% endblock %}
''')

print("=" * 50)
print("✅ TOUS LES TEMPLATES ONT ÉTÉ CRÉÉS AVEC SUCCÈS !")
print("=" * 50)
print("Templates créés :")
print("  - base.html")
print("  - login.html")
print("  - dashboard.html")
print("  - clients.html")
print("  - client_form.html")
print("  - employees.html")
print("  - employee_form.html")
print("  - suppliers.html")
print("  - supplier_form.html")
print("  - orders.html")
print("  - order_form.html")
print("  - order_detail.html")
print("  - proformats_list.html")
print("=" * 50)
print("Maintenant, redémarrez l'application :")
print("1. Ctrl+C dans le terminal")
print("2. python app.py")
print("=" * 50)