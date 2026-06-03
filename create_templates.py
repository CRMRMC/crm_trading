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
        .sidebar {
            min-height: 100vh;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        .sidebar .nav-link {
            color: white;
            padding: 10px 20px;
            margin: 5px 0;
            border-radius: 5px;
            transition: all 0.3s;
        }
        .sidebar .nav-link:hover {
            background: rgba(255,255,255,0.2);
            transform: translateX(5px);
        }
        .sidebar .nav-link.active {
            background: rgba(255,255,255,0.3);
        }
        .main-content {
            padding: 20px;
        }
        .status-badge {
            padding: 5px 10px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: bold;
        }
        .status-Nouvelle { background: #ffc107; color: #000; }
        .status-En-cours { background: #17a2b8; color: #fff; }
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
                        <li class="nav-item">
                            <a class="nav-link" href="{{ url_for('dashboard') }}">
                                <i class="fas fa-tachometer-alt"></i> Dashboard
                            </a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="{{ url_for('orders') }}">
                                <i class="fas fa-shopping-cart"></i> Commandes
                            </a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="{{ url_for('proformats') }}">
                                <i class="fas fa-file-pdf"></i> Proformats
                            </a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="{{ url_for('suppliers') }}">
                                <i class="fas fa-truck"></i> Fournisseurs
                            </a>
                        </li>
                        {% if current_user.role == 'admin' %}
                        <li class="nav-item">
                            <a class="nav-link" href="{{ url_for('clients') }}">
                                <i class="fas fa-users"></i> Clients
                            </a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="{{ url_for('employees') }}">
                                <i class="fas fa-user-tie"></i> Employés
                            </a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="{{ url_for('add_order') }}">
                                <i class="fas fa-plus-circle"></i> Nouvelle Commande
                            </a>
                        </li>
                        {% endif %}
                        <li class="nav-item mt-5">
                            <a class="nav-link" href="{{ url_for('logout') }}">
                                <i class="fas fa-sign-out-alt"></i> Déconnexion
                            </a>
                        </li>
                    </ul>
                </div>
            </nav>
            <main class="col-md-10 ms-sm-auto px-md-4 main-content">
                {% with messages = get_flashed_messages() %}
                    {% if messages %}
                        {% for message in messages %}
                            <div class="alert alert-info alert-dismissible fade show" role="alert">
                                {{ message }}
                                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                            </div>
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
                <div class="card-header bg-primary text-white text-center">
                    <h4 class="mb-0">CRM Trading</h4>
                </div>
                <div class="card-body">
                    <form method="POST">
                        <div class="mb-3">
                            <label>Nom d'utilisateur</label>
                            <input type="text" name="username" class="form-control" required autofocus>
                        </div>
                        <div class="mb-3">
                            <label>Mot de passe</label>
                            <input type="password" name="password" class="form-control" required>
                        </div>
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
    <div class="col-md-3">
        <div class="card text-white bg-primary mb-3">
            <div class="card-body">
                <h5 class="card-title">Total Commandes</h5>
                <h2>{{ total_orders }}</h2>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card text-white bg-warning mb-3">
            <div class="card-body">
                <h5 class="card-title">Commandes en cours</h5>
                <h2>{{ pending_orders }}</h2>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card text-white bg-success mb-3">
            <div class="card-body">
                <h5 class="card-title">Clients</h5>
                <h2>{{ clients_count }}</h2>
            </div>
        </div>
    </div>
    {% if current_user.role == 'admin' %}
    <div class="col-md-3">
        <div class="card text-white bg-info mb-3">
            <div class="card-body">
                <h5 class="card-title">Employés</h5>
                <h2>{{ employees_count }}</h2>
            </div>
        </div>
    </div>
    {% endif %}
</div>
<h3 class="mt-4">Dernières commandes</h3>
<table class="table table-striped">
    <thead>
        <tr><th>N° Commande</th><th>Client</th><th>Assigné à</th><th>Statut</th><th>Date</th></tr>
    </thead>
    <tbody>
        {% for order in orders %}
        <tr>
            <td><a href="{{ url_for('order_detail', id=order.id) }}">{{ order.order_number }}</a></td>
            <td>{{ order.client.first_name }} {{ order.client.last_name }}</td>
            <td>{{ order.assigned_employee.first_name }} {{ order.assigned_employee.last_name }}</td>
            <td><span class="status-badge status-{{ order.status.split()[0] }}">{{ order.status }}</span></td>
            <td>{{ order.creation_date.strftime('%Y-%m-%d') }}</td>
        </tr>
        {% endfor %}
    </tbody>
</table>
{% endblock %}
''')

print("✅ Tous les templates HTML ont été créés avec succès !")
print("📁 Dossier templates/ avec :")
print("   - base.html")
print("   - login.html")
print("   - dashboard.html")
print("   (Les autres templates seront créés au besoin)")