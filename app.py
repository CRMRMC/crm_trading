from flask import Flask, render_template, redirect, url_for, flash, request, send_from_directory
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from database import db, User, Client, Supplier, Order, OrderAttachment, OrderStatusHistory, Comment, Proformat, Product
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
            status='Libre',
            can_create_orders='can_create_orders' in request.form
        )
        db.session.add(user)
        db.session.commit()
        flash('Team member added successfully')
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
        employee.can_create_orders = 'can_create_orders' in request.form  # ← AJOUTEZ CETTE LIGN
        if request.form.get('password'):
            employee.password_hash = generate_password_hash(request.form['password'])
        db.session.commit()
        flash('Team member updated successfully')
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
    flash('Team member deleted')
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
    # Autoriser les admins OU les employés avec permission can_create_orders
    if current_user.role != 'admin' and not getattr(current_user, 'can_create_orders', False):
        flash('Accès non autorisé - Vous n\'avez pas la permission de créer des commandes')
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        employee_id = request.form.get('employee_id')
        if request.form.get('auto_assign') == 'on':
            # Prend le premier employé, peu importe son statut
            any_employee = User.query.filter_by(role='employee').first()
            if any_employee:
                employee_id = any_employee.id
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
    statuses = ['New Order', 'In Progress', 'Waiting for Supplier', 
            'Waiting for Admin', 'Proformat Established', 'Validated', 'Completed', 'Cancelled']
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
        flash('STATUS UPDATED')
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

@app.route('/order/edit_client/<int:id>', methods=['POST'])
@login_required
def edit_order_client(id):
    if current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('order_detail', id=id))
    
    order = Order.query.get_or_404(id)
    order.client_id = request.form['client_id']
    db.session.commit()
    flash('Client updated successfully')
    return redirect(url_for('order_detail', id=id))
@app.route('/uploads/<folder>/<filename>')
@login_required
def uploaded_file(folder, filename):
    from flask import send_from_directory
    import os
    
    # Déterminer le dossier
    if folder == 'order_files':
        directory = os.path.join('uploads', 'order_files')
    elif folder == 'proformats':
        directory = os.path.join('uploads', 'proformats')
    else:
        return "Folder not found", 404
    
    # Vérifier que le fichier existe
    file_path = os.path.join(directory, filename)
    if not os.path.exists(file_path):
        return "File not found", 404
    
    return send_from_directory(directory, filename)
# Routes pour les produits
@app.route('/products')
@login_required
def products():
    products = Product.query.all()
    return render_template('products.html', products=products)

@app.route('/product/add', methods=['GET', 'POST'])
@login_required
def add_product():
    if current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        product = Product(
            reference=request.form.get('reference'),
            name=request.form['name'],
            description=request.form.get('description'),
            price=float(request.form.get('price', 0)),
            stock=int(request.form.get('stock', 0)),
            supplier_id=request.form.get('supplier_id') or None
        )
        db.session.add(product)
        db.session.commit()
        flash('Product added successfully')
        return redirect(url_for('products'))
    
    suppliers = Supplier.query.all()
    return render_template('product_form.html', suppliers=suppliers)

@app.route('/product/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_product(id):
    if current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('dashboard'))
    
    product = Product.query.get_or_404(id)
    if request.method == 'POST':
        product.reference = request.form.get('reference')
        product.name = request.form['name']
        product.description = request.form.get('description')
        product.price = float(request.form.get('price', 0))
        product.stock = int(request.form.get('stock', 0))
        product.supplier_id = request.form.get('supplier_id') or None
        db.session.commit()
        flash('Product updated successfully')
        return redirect(url_for('products'))
    
    suppliers = Supplier.query.all()
    return render_template('product_form.html', product=product, suppliers=suppliers)

@app.route('/product/link/<int:id>', methods=['GET', 'POST'])
@login_required
def link_product_supplier(id):
    if current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('dashboard'))
    
    product = Product.query.get_or_404(id)
    if request.method == 'POST':
        supplier_id = request.form.get('supplier_id')
        product.supplier_id = supplier_id if supplier_id else None
        db.session.commit()
        flash('Supplier linked successfully')
        return redirect(url_for('products'))
    
    suppliers = Supplier.query.all()
    return render_template('link_product_supplier.html', product=product, suppliers=suppliers)

@app.route('/product/unlink/<int:id>')
@login_required
def unlink_product_supplier(id):
    if current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('dashboard'))
    
    product = Product.query.get_or_404(id)
    product.supplier_id = None
    db.session.commit()
    flash('Supplier unlinked')
    return redirect(url_for('products'))

@app.route('/product/delete/<int:id>')
@login_required
def delete_product(id):
    if current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('dashboard'))
    
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted')
    return redirect(url_for('products'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=True, port=5000)
