import os

# Créer les dossiers nécessaires
os.makedirs('templates', exist_ok=True)
os.makedirs('static', exist_ok=True)
os.makedirs('uploads/order_files', exist_ok=True)
os.makedirs('uploads/proformats', exist_ok=True)

# ==================== FICHIER 1: config.py ====================
with open('config.py', 'w', encoding='utf-8') as f:
    f.write('''import os

class Config:
    SECRET_KEY = 'votre_cle_secrete_ici_123456789'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///crm_trading.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    UPLOAD_FOLDER_ORDERS = 'uploads/order_files'
    UPLOAD_FOLDER_PROFORMATS = 'uploads/proformats'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}
''')

# ==================== FICHIER 2: database.py ====================
with open('database.py', 'w', encoding='utf-8') as f:
    f.write('''from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    first_name = db.Column(db.String(80))
    last_name = db.Column(db.String(80))
    email = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    status = db.Column(db.String(20), default='Libre')
    
    assigned_orders = db.relationship('Order', backref='assigned_employee', foreign_keys='Order.employee_id')
    created_orders = db.relationship('Order', backref='created_by_admin', foreign_keys='Order.created_by')
    comments = db.relationship('Comment', backref='author', lazy='dynamic')
    status_changes = db.relationship('OrderStatusHistory', backref='changed_by_user', lazy='dynamic')

class Client(db.Model):
    __tablename__ = 'clients'
    
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    company = db.Column(db.String(150))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    address = db.Column(db.Text)
    notes = db.Column(db.Text)
    
    orders = db.relationship('Order', backref='client', lazy='dynamic')

class Supplier(db.Model):
    __tablename__ = 'suppliers'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    contact_phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    address = db.Column(db.Text)
    internal_notes = db.Column(db.Text)
    created_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    created_by = db.relationship('User', foreign_keys=[created_by_id])

class Order(db.Model):
    __tablename__ = 'orders'
    
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(50), unique=True, nullable=False)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    employee_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    creation_date = db.Column(db.DateTime, default=datetime.utcnow)
    order_text = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(50), default='Nouvelle commande')
    
    comments = db.relationship('Comment', backref='order', lazy='dynamic', cascade='all, delete-orphan')
    status_history = db.relationship('OrderStatusHistory', backref='order', lazy='dynamic', cascade='all, delete-orphan')
    proformats = db.relationship('Proformat', backref='order', lazy='dynamic', cascade='all, delete-orphan')
    attachments = db.relationship('OrderAttachment', backref='order', lazy='dynamic', cascade='all, delete-orphan')

class OrderAttachment(db.Model):
    __tablename__ = 'order_attachments'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    filename = db.Column(db.String(200), nullable=False)
    filepath = db.Column(db.String(300), nullable=False)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    file_type = db.Column(db.String(10))

class OrderStatusHistory(db.Model):
    __tablename__ = 'order_status_history'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    changed_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    changed_at = db.Column(db.DateTime, default=datetime.utcnow)
    old_status = db.Column(db.String(50), nullable=False)
    new_status = db.Column(db.String(50), nullable=False)

class Comment(db.Model):
    __tablename__ = 'comments'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    content = db.Column(db.Text, nullable=False)

class Proformat(db.Model):
    __tablename__ = 'proformats'
    
    id = db.Column(db.Integer, primary_key=True)
    reference = db.Column(db.String(50), unique=True, nullable=False)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    supplier_id = db.Column(db.Integer, db.ForeignKey('supplier.id'), nullable=False)
    filename = db.Column(db.String(200), nullable=False)
    filepath = db.Column(db.String(300), nullable=False)
    creation_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    supplier = db.relationship('Supplier', foreign_keys=[supplier_id])
''')

# ==================== FICHIER 3: app.py ====================
with open('app.py', 'w', encoding='utf-8') as f:
    f.write('''from flask import Flask, render_template, redirect, url_for, flash, request, send_from_directory
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from database import db, User, Client, Supplier, Order, OrderAttachment, OrderStatusHistory, Comment, Proformat
from config import Config
from datetime import datetime
import os

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

os.makedirs(Config.UPLOAD_FOLDER_ORDERS, exist_ok=True)
os.makedirs(Config.UPLOAD_FOLDER_PROFORMATS, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

def generate_order_number():
    today = datetime.now().strftime('%Y-%m-%d')
    prefix = today
    last_order = Order.query.filter(Order.order_number.like(f'{prefix}-%')).order_by(Order.order_number.desc()).first()
    if last_order:
        last_num = int(last_order.order_number.split('-')[-1])
        new_num = last_num + 1
    else:
        new_num = 1
    return f"{prefix}-{new_num:03d}"

def generate_proformat_reference():
    today = datetime.now().strftime('%Y-%m-%d')
    prefix = f"PF-{today}"
    last_proformat = Proformat.query.filter(Proformat.reference.like(f'{prefix}-%')).order_by(Proformat.reference.desc()).first()
    if last_proformat:
        last_num = int(last_proformat.reference.split('-')[-1])
        new_num = last_num + 1
    else:
        new_num = 1
    return f"{prefix}-{new_num:03d}"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
@login_required
def index():
    return redirect(url_for('dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Identifiants invalides')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'admin':
        orders = Order.query.order_by(Order.creation_date.desc()).limit(10).all()
        total_orders = Order.query.count()
        pending_orders = Order.query.filter(Order.status.in_(['Nouvelle commande', 'En cours de traitement', 'En attente fournisseur'])).count()
        clients_count = Client.query.count()
        employees_count = User.query.filter_by(role='employee').count()
    else:
        orders = Order.query.filter_by(employee_id=current_user.id).order_by(Order.creation_date.desc()).limit(10).all()
        total_orders = Order.query.filter_by(employee_id=current_user.id).count()
        pending_orders = Order.query.filter(Order.employee_id == current_user.id, Order.status.in_(['Nouvelle commande', 'En cours de traitement', 'En attente fournisseur'])).count()
        clients_count = Client.query.count()
        employees_count = 0
    return render_template('dashboard.html', orders=orders, total_orders=total_orders, pending_orders=pending_orders, clients_count=clients_count, employees_count=employees_count)

@app.route('/clients')
@login_required
def clients():
    if current_user.role != 'admin':
        flash('Accès non autorisé')
        return redirect(url_for('dashboard'))
    clients = Client.query.all()
    return render_template('clients.html', clients=clients)

@app.route('/client/add', methods=['GET', 'POST'])
@login_required
def add_client():
    if current_user.role != 'admin':
        flash('Accès non autorisé')
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        client = Client(
            first_name=request.form['first_name'],
            last_name=request.form['last_name'],
            company=request.form.get('company', ''),
            phone=request.form.get('phone', ''),
            email=request.form.get('email', ''),
            address=request.form.get('address', ''),
            notes=request.form.get('notes', '')
        )
        db.session.add(client)
        db.session.commit()
        flash('Client ajouté avec succès')
        return redirect(url_for('clients'))
    return render_template('client_form.html')

@app.route('/client/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_client(id):
    if current_user.role != 'admin':
        flash('Accès non autorisé')
        return redirect(url_for('dashboard'))
    client = Client.query.get_or_404(id)
    if request.method == 'POST':
        client.first_name = request.form['first_name']
        client.last_name = request.form['last_name']
        client.company = request.form.get('company', '')
        client.phone = request.form.get('phone', '')
        client.email = request.form.get('email', '')
        client.address = request.form.get('address', '')
        client.notes = request.form.get('notes', '')
        db.session.commit()
        flash('Client modifié avec succès')
        return redirect(url_for('clients'))
    return render_template('client_form.html', client=client)

@app.route('/client/delete/<int:id>')
@login_required
def delete_client(id):
    if current_user.role != 'admin':
        flash('Accès non autorisé')
        return redirect(url_for('dashboard'))
    client = Client.query.get_or_404(id)
    db.session.delete(client)
    db.session.commit()
    flash('Client supprimé')
    return redirect(url_for('clients'))

@app.route('/employees')
@login_required
def employees():
    if current_user.role != 'admin':
        flash('Accès non autorisé')
        return redirect(url_for('dashboard'))
    employees = User.query.filter_by(role='employee').all()
    return render_template('employees.html', employees=employees)

@app.route('/employee/add', methods=['GET', 'POST'])
@login_required
def add_employee():
    if current_user.role != 'admin':
        flash('Accès non autorisé')
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        user = User(
            username=request.form['username'],
            password_hash=generate_password_hash(request.form['password']),
            role='employee',
            first_name=request.form['first_name'],
            last_name=request.form['last_name'],
            email=request.form.get('email', ''),
            phone=request.form.get('phone', ''),
            status='Libre'
        )
        db.session.add(user)
        db.session.commit()
        flash('Employé ajouté avec succès')
        return redirect(url_for('employees'))
    return render_template('employee_form.html')

@app.route('/employee/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_employee(id):
    if current_user.role != 'admin':
        flash('Accès non autorisé')
        return redirect(url_for('dashboard'))
    employee = User.query.get_or_404(id)
    if request.method == 'POST':
        employee.first_name = request.form['first_name']
        employee.last_name = request.form['last_name']
        employee.email = request.form.get('email', '')
        employee.phone = request.form.get('phone', '')
        employee.status = request.form.get('status', 'Libre')
        if request.form.get('password'):
            employee.password_hash = generate_password_hash(request.form['password'])
        db.session.commit()
        flash('Employé modifié avec succès')
        return redirect(url_for('employees'))
    return render_template('employee_form.html', employee=employee)

@app.route('/employee/delete/<int:id>')
@login_required
def delete_employee(id):
    if current_user.role != 'admin':
        flash('Accès non autorisé')
        return redirect(url_for('dashboard'))
    employee = User.query.get_or_404(id)
    db.session.delete(employee)
    db.session.commit()
    flash('Employé supprimé')
    return redirect(url_for('employees'))

@app.route('/suppliers')
@login_required
def suppliers():
    suppliers = Supplier.query.all()
    can_edit = (current_user.role == 'admin')
    return render_template('suppliers.html', suppliers=suppliers, can_edit=can_edit)

@app.route('/supplier/add', methods=['GET', 'POST'])
@login_required
def add_supplier():
    if request.method == 'POST':
        supplier = Supplier(
            name=request.form['name'],
            contact_phone=request.form.get('contact_phone', ''),
            email=request.form.get('email', ''),
            address=request.form.get('address', ''),
            internal_notes=request.form.get('internal_notes', ''),
            created_by_id=current_user.id
        )
        db.session.add(supplier)
        db.session.commit()
        flash('Fournisseur ajouté avec succès')
        return redirect(url_for('suppliers'))
    return render_template('supplier_form.html')

@app.route('/supplier/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_supplier(id):
    if current_user.role != 'admin':
        flash('Accès non autorisé')
        return redirect(url_for('suppliers'))
    supplier = Supplier.query.get_or_404(id)
    if request.method == 'POST':
        supplier.name = request.form['name']
        supplier.contact_phone = request.form.get('contact_phone', '')
        supplier.email = request.form.get('email', '')
        supplier.address = request.form.get('address', '')
        supplier.internal_notes = request.form.get('internal_notes', '')
        db.session.commit()
        flash('Fournisseur modifié avec succès')
        return redirect(url_for('suppliers'))
    return render_template('supplier_form.html', supplier=supplier)

@app.route('/supplier/delete/<int:id>')
@login_required
def delete_supplier(id):
    if current_user.role != 'admin':
        flash('Accès non autorisé')
        return redirect(url_for('suppliers'))
    supplier = Supplier.query.get_or_404(id)
    db.session.delete(supplier)
    db.session.commit()
    flash('Fournisseur supprimé')
    return redirect(url_for('suppliers'))

@app.route('/orders')
@login_required
def orders():
    if current_user.role == 'admin':
        orders = Order.query.order_by(Order.creation_date.desc()).all()
    else:
        orders = Order.query.all()
    return render_template('orders.html', orders=orders, role=current_user.role)

@app.route('/order/add', methods=['GET', 'POST'])
@login_required
def add_order():
    if current_user.role != 'admin':
        flash('Accès non autorisé')
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        employee_id = request.form.get('employee_id')
        if request.form.get('auto_assign') == 'on':
            free_employee = User.query.filter_by(role='employee', status='Libre').first()
            if free_employee:
                employee_id = free_employee.id
        order_number = generate_order_number()
        order = Order(
            order_number=order_number,
            client_id=request.form['client_id'],
            employee_id=employee_id,
            created_by=current_user.id,
            order_text=request.form['order_text'],
            status='Nouvelle commande'
        )
        db.session.add(order)
        db.session.commit()
        files = request.files.getlist('attachments')
        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(Config.UPLOAD_FOLDER_ORDERS, filename)
                file.save(filepath)
                attachment = OrderAttachment(
                    order_id=order.id,
                    filename=filename,
                    filepath=filepath,
                    file_type=filename.rsplit('.', 1)[1].lower()
                )
                db.session.add(attachment)
        db.session.commit()
        flash('Commande créée avec succès')
        return redirect(url_for('orders'))
    clients = Client.query.all()
    employees = User.query.filter_by(role='employee').all()
    return render_template('order_form.html', clients=clients, employees=employees)

@app.route('/order/<int:id>')
@login_required
def order_detail(id):
    order = Order.query.get_or_404(id)
    can_edit_status = (current_user.role == 'admin' or order.employee_id == current_user.id)
    can_add_proformat = (current_user.role == 'employee' and order.employee_id == current_user.id)
    statuses = ['Nouvelle commande', 'En cours de traitement', 'En attente fournisseur', 'En attente admin', 'Proformat établi', 'Validée', 'Terminée', 'Annulée']
    suppliers = Supplier.query.all()
    return render_template('order_detail.html', order=order, can_edit_status=can_edit_status, can_add_proformat=can_add_proformat, statuses=statuses, suppliers=suppliers)

@app.route('/order/update_status/<int:id>', methods=['POST'])
@login_required
def update_order_status(id):
    order = Order.query.get_or_404(id)
    if current_user.role != 'admin' and order.employee_id != current_user.id:
        flash('Accès non autorisé')
        return redirect(url_for('order_detail', id=id))
    old_status = order.status
    new_status = request.form['status']
    if old_status != new_status:
        history = OrderStatusHistory(order_id=order.id, changed_by=current_user.id, old_status=old_status, new_status=new_status)
        order.status = new_status
        db.session.add(history)
        db.session.commit()
        flash('Statut mis à jour')
    return redirect(url_for('order_detail', id=id))

@app.route('/order/add_comment/<int:id>', methods=['POST'])
@login_required
def add_comment(id):
    order = Order.query.get_or_404(id)
    comment = Comment(order_id=order.id, author_id=current_user.id, content=request.form['content'])
    db.session.add(comment)
    db.session.commit()
    flash('Commentaire ajouté')
    return redirect(url_for('order_detail', id=id))

@app.route('/order/delete_comment/<int:id>')
@login_required
def delete_comment(id):
    if current_user.role != 'admin':
        flash('Accès non autorisé')
        return redirect(url_for('dashboard'))
    comment = Comment.query.get_or_404(id)
    order_id = comment.order_id
    db.session.delete(comment)
    db.session.commit()
    flash('Commentaire supprimé')
    return redirect(url_for('order_detail', id=order_id))

@app.route('/order/add_proformat/<int:id>', methods=['POST'])
@login_required
def add_proformat(id):
    order = Order.query.get_or_404(id)
    if current_user.role != 'employee' or order.employee_id != current_user.id:
        flash('Accès non autorisé')
        return redirect(url_for('order_detail', id=id))
    if 'proformat_file' not in request.files:
        flash('Aucun fichier')
        return redirect(url_for('order_detail', id=id))
    file = request.files['proformat_file']
    if file and allowed_file(file.filename) and file.filename.lower().endswith('.pdf'):
        filename = secure_filename(f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
        filepath = os.path.join(Config.UPLOAD_FOLDER_PROFORMATS, filename)
        file.save(filepath)
        proformat = Proformat(reference=generate_proformat_reference(), order_id=order.id, supplier_id=request.form['supplier_id'], filename=filename, filepath=filepath)
        db.session.add(proformat)
        db.session.commit()
        flash('Proformat ajouté')
    else:
        flash('Format de fichier non supporté (PDF uniquement)')
    return redirect(url_for('order_detail', id=id))

@app.route('/proformats')
@login_required
def proformats():
    proformats = Proformat.query.order_by(Proformat.creation_date.desc()).all()
    suppliers = Supplier.query.all()
    clients = Client.query.all()
    return render_template('proformats_list.html', proformats=proformats, suppliers=suppliers, clients=clients)

@app.route('/uploads/<folder>/<filename>')
@login_required
def uploaded_file(folder, filename):
    if folder == 'order_files':
        return send_from_directory(Config.UPLOAD_FOLDER_ORDERS, filename)
    else:
        return send_from_directory(Config.UPLOAD_FOLDER_PROFORMATS, filename)

if __name__ == '__main__':
    app.run(debug=True)
''')

# ==================== FICHIER 4: init_db.py ====================
with open('init_db.py', 'w', encoding='utf-8') as f:
    f.write('''from app import app, db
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
''')

print("\n" + "="*50)
print("✅ TOUS LES FICHIERS ONT ÉTÉ CRÉÉS AVEC SUCCÈS !")
print("="*50)
print("Fichiers créés :")
print("  📄 config.py")
print("  📄 database.py")
print("  📄 app.py")
print("  📄 init_db.py")
print("  📁 templates/ (dossier)")
print("  📁 static/ (dossier)")
print("  📁 uploads/ (dossier)")
print("="*50)
print("\n📌 PROCHAINES ÉTAPES :")
print("1. Exécutez : python init_db.py")
print("2. Exécutez : python app.py")
print("3. Ouvrez http://localhost:5000")
print("4. Connectez-vous avec admin/admin123")
print("="*50)