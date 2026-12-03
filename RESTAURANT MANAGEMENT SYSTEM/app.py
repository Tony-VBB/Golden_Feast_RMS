from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, FloatField, IntegerField, SelectField, TextAreaField, BooleanField
from wtforms.validators import DataRequired, Email, Length
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:630033@localhost:3306/rms'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default='admin')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class MenuItem(db.Model):
    __tablename__ = 'menu_item'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.DECIMAL(10, 2), nullable=False)
    prep_time = db.Column(db.Integer, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    available = db.Column(db.Boolean, default=True)
    featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Customer(db.Model):
    __tablename__ = 'customer'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Order(db.Model):
    __tablename__ = 'order'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_number = db.Column(db.String(20), unique=True, nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=False)
    order_type = db.Column(db.String(20), nullable=False)  # dine-in, takeaway, delivery
    table_number = db.Column(db.String(20))
    total_amount = db.Column(db.DECIMAL(10, 2), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, preparing, completed, cancelled
    payment_status = db.Column(db.String(20), default='pending')  # pending, paid
    payment_method = db.Column(db.String(20), default='cash')
    special_notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    customer = db.relationship('Customer', backref='orders')

class OrderItem(db.Model):
    __tablename__ = 'order_item'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    menu_item_id = db.Column(db.Integer, db.ForeignKey('menu_item.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.DECIMAL(10, 2), nullable=False)
    
    order = db.relationship('Order', backref='items')
    menu_item = db.relationship('MenuItem', backref='order_items')

class InventoryItem(db.Model):
    __tablename__ = 'inventory_item'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    current_stock = db.Column(db.DECIMAL(10, 2), nullable=False)
    min_stock = db.Column(db.DECIMAL(10, 2), nullable=False)
    unit = db.Column(db.String(20), nullable=False)
    unit_cost = db.Column(db.DECIMAL(10, 2), nullable=False)
    supplier = db.Column(db.String(100))
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Staff(db.Model):
    __tablename__ = 'staff'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    employee_id = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    role = db.Column(db.String(50), nullable=False)
    salary = db.Column(db.DECIMAL(10, 2), nullable=False)
    hire_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Forms
class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])

class MenuItemForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    description = TextAreaField('Description')
    price = FloatField('Price', validators=[DataRequired()])
    prep_time = IntegerField('Prep Time (minutes)', validators=[DataRequired()])
    category = SelectField('Category', choices=[
        ('appetizers', 'Appetizers'),
        ('main', 'Main Courses'),
        ('beverages', 'Beverages'),
        ('desserts', 'Desserts')
    ], validators=[DataRequired()])
    available = BooleanField('Available')
    featured = BooleanField('Featured')

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        # ⚠️ Ignore real validation and always "log in"
        # For testing/demo purposes only
        user = User.query.first()  # just grab the first user in the DB
        if not user:
            flash("No users exist in the database!")
            return redirect(url_for('login'))

        login_user(user)  # log in no matter what username/password is entered
        return redirect(url_for('dashboard'))

    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

@app.route('/menu')
@login_required
def menu():
    return render_template('menu.html')

@app.route('/orders')
@login_required
def orders():
    return render_template('orders.html')

@app.route('/inventory')
@login_required
def inventory():
    return render_template('inventory.html')

@app.route('/staff')
@login_required
def staff():
    return render_template('staff.html')

@app.route('/analytics')
@login_required
def analytics():
    return render_template('analytics.html')

# API Routes
@app.route('/api/dashboard-stats')
@login_required
def dashboard_stats():
    today = datetime.now().date()
    yesterday = today - timedelta(days=1)
    
    # Today's stats
    today_orders = Order.query.filter(db.func.date(Order.created_at) == today).all()
    today_sales = sum(float(order.total_amount) for order in today_orders)
    today_customers = len(set(order.customer_id for order in today_orders))
    
    # Yesterday's stats for comparison
    yesterday_orders = Order.query.filter(db.func.date(Order.created_at) == yesterday).all()
    yesterday_sales = sum(float(order.total_amount) for order in yesterday_orders)
    yesterday_customers = len(set(order.customer_id for order in yesterday_orders))
    
    # Calculate changes
    sales_change = ((today_sales - yesterday_sales) / yesterday_sales * 100) if yesterday_sales > 0 else 0
    orders_change = ((len(today_orders) - len(yesterday_orders)) / len(yesterday_orders) * 100) if len(yesterday_orders) > 0 else 0
    customers_change = ((today_customers - yesterday_customers) / yesterday_customers * 100) if yesterday_customers > 0 else 0
    
    avg_order_value = today_sales / len(today_orders) if len(today_orders) > 0 else 0
    yesterday_avg = yesterday_sales / len(yesterday_orders) if len(yesterday_orders) > 0 else 0
    avg_change = ((avg_order_value - yesterday_avg) / yesterday_avg * 100) if yesterday_avg > 0 else 0
    
    return jsonify({
        'today_sales': today_sales,
        'sales_change': sales_change,
        'orders_count': len(today_orders),
        'orders_change': orders_change,
        'customers_count': today_customers,
        'customers_change': customers_change,
        'avg_order_value': avg_order_value,
        'avg_change': avg_change
    })

@app.route('/api/recent-orders')
@login_required
def recent_orders():
    orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    orders_data = []
    
    for order in orders:
        items_text = ', '.join([f"{item.quantity}x {item.menu_item.name}" for item in order.items])
        orders_data.append({
            'id': order.order_number,
            'customer_name': order.customer.name,
            'items': items_text,
            'amount': float(order.total_amount),
            'status': order.status,
            'time': order.created_at.strftime('%d/%m/%Y, %H:%M:%S')
        })
    
    return jsonify(orders_data)

@app.route('/api/menu-items')
@login_required
def get_menu_items():
    category = request.args.get('category', 'all')
    search = request.args.get('search', '')
    
    query = MenuItem.query
    
    if category != 'all':
        query = query.filter(MenuItem.category == category)
    
    if search:
        query = query.filter(MenuItem.name.contains(search) | MenuItem.description.contains(search))
    
    items = query.all()
    items_data = []
    
    for item in items:
        items_data.append({
            'id': item.id,
            'name': item.name,
            'description': item.description,
            'price': float(item.price),
            'prep_time': item.prep_time,
            'category': item.category,
            'available': item.available,
            'featured': item.featured
        })
    
    return jsonify(items_data)

@app.route('/api/menu-items', methods=['POST'])
@login_required
def add_menu_item():
    data = request.json
    
    item = MenuItem(
        name=data['name'],
        description=data['description'],
        price=data['price'],
        prep_time=data['prep_time'],
        category=data['category'],
        available=data.get('available', True),
        featured=data.get('featured', False)
    )
    
    db.session.add(item)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Menu item added successfully'})

@app.route('/api/menu-items/<int:item_id>/toggle-availability', methods=['POST'])
@login_required
def toggle_menu_availability(item_id):
    item = MenuItem.query.get_or_404(item_id)
    item.available = not item.available
    db.session.commit()
    
    return jsonify({'success': True, 'available': item.available})

@app.route('/api/orders')
@login_required
def get_orders():
    orders = Order.query.order_by(Order.created_at.desc()).all()
    orders_data = []
    
    for order in orders:
        orders_data.append({
            'id': order.order_number,
            'customer': {
                'name': order.customer.name,
                'phone': order.customer.phone
            },
            'type': order.order_type,
            'table': order.table_number or 'N/A',
            'amount': float(order.total_amount),
            'status': order.status,
            'payment': order.payment_status,
            'time': order.created_at.strftime('%d/%m/%Y, %H:%M:%S')
        })
    
    return jsonify(orders_data)

@app.route('/api/orders', methods=['POST'])
@login_required
def create_order():
    data = request.json
    
    # Create or get customer
    customer = Customer.query.filter_by(phone=data['phone']).first()
    if not customer:
        customer = Customer(
            name=data['customer_name'],
            phone=data['phone'],
            email=data.get('email', '')
        )
        db.session.add(customer)
        db.session.flush()
    
    # Generate order number
    order_number = f"ORD-{random.randint(100000, 999999)}"
    
    # Calculate total
    total_amount = 0
    for item in data['items']:
        menu_item = MenuItem.query.get(item['menu_item_id'])
        total_amount += float(menu_item.price) * item['quantity']
    
    # Create order
    order = Order(
        order_number=order_number,
        customer_id=customer.id,
        order_type=data['order_type'],
        table_number=data.get('table_number'),
        total_amount=total_amount,
        payment_method=data.get('payment_method', 'cash'),
        special_notes=data.get('special_notes', '')
    )
    
    db.session.add(order)
    db.session.flush()
    
    # Add order items
    for item in data['items']:
        menu_item = MenuItem.query.get(item['menu_item_id'])
        order_item = OrderItem(
            order_id=order.id,
            menu_item_id=item['menu_item_id'],
            quantity=item['quantity'],
            price=menu_item.price
        )
        db.session.add(order_item)
    
    db.session.commit()
    
    return jsonify({'success': True, 'order_number': order_number})

@app.route('/api/orders/<order_number>/status', methods=['PUT'])
@login_required
def update_order_status(order_number):
    data = request.json
    order = Order.query.filter_by(order_number=order_number).first_or_404()
    
    if 'status' in data:
        order.status = data['status']
    if 'payment_status' in data:
        order.payment_status = data['payment_status']
    
    order.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Order status updated successfully'})

@app.route('/api/inventory')
@login_required
def get_inventory():
    items = InventoryItem.query.all()
    inventory_data = []
    
    for item in items:
        status = 'good'
        if float(item.current_stock) <= float(item.min_stock):
            status = 'low'
        elif float(item.current_stock) <= float(item.min_stock) * 1.5:
            status = 'warning'
        
        inventory_data.append({
            'id': item.id,
            'name': item.name,
            'category': item.category,
            'current_stock': float(item.current_stock),
            'min_stock': float(item.min_stock),
            'unit': item.unit,
            'unit_cost': float(item.unit_cost),
            'supplier': item.supplier or 'No supplier',
            'status': status,
            'last_updated': item.last_updated.strftime('%d/%m/%Y, %H:%M:%S')
        })
    
    return jsonify(inventory_data)

@app.route('/api/inventory', methods=['POST'])
@login_required
def add_inventory_item():
    data = request.json
    
    item = InventoryItem(
        name=data['name'],
        category=data['category'],
        current_stock=data['current_stock'],
        min_stock=data['min_stock'],
        unit=data['unit'],
        unit_cost=data['unit_cost'],
        supplier=data.get('supplier', '')
    )
    
    db.session.add(item)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Inventory item added successfully'})

@app.route('/api/inventory/<int:item_id>/update-stock', methods=['PUT'])
@login_required
def update_inventory_stock(item_id):
    data = request.json
    item = InventoryItem.query.get_or_404(item_id)
    
    if 'current_stock' in data:
        item.current_stock = data['current_stock']
    if 'min_stock' in data:
        item.min_stock = data['min_stock']
    
    item.last_updated = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Inventory updated successfully'})

@app.route('/api/staff')
@login_required
def get_staff():
    staff_members = Staff.query.all()
    staff_data = []
    
    for member in staff_members:
        staff_data.append({
            'id': member.id,
            'employee_id': member.employee_id,
            'name': member.name,
            'email': member.email,
            'phone': member.phone,
            'role': member.role,
            'salary': float(member.salary),
            'hire_date': member.hire_date.strftime('%d/%m/%Y'),
            'status': member.status
        })
    
    return jsonify(staff_data)

@app.route('/api/staff', methods=['POST'])
@login_required
def add_staff():
    data = request.json
    
    # Generate employee ID if not provided
    if not data.get('employee_id'):
        last_emp = Staff.query.order_by(Staff.employee_id.desc()).first()
        if last_emp:
            last_num = int(last_emp.employee_id.replace('EMP', ''))
            data['employee_id'] = f"EMP{last_num + 1:03d}"
        else:
            data['employee_id'] = "EMP001"
    
    member = Staff(
        employee_id=data['employee_id'],
        name=data['name'],
        email=data['email'],
        phone=data['phone'],
        role=data['role'],
        salary=data['salary'],
        hire_date=datetime.strptime(data['hire_date'], '%Y-%m-%d').date(),
        status=data.get('status', 'active')
    )
    
    db.session.add(member)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Staff member added successfully'})

@app.route('/api/staff/<int:staff_id>/status', methods=['PUT'])
@login_required
def update_staff_status(staff_id):
    data = request.json
    member = Staff.query.get_or_404(staff_id)
    
    member.status = data['status']
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Staff status updated successfully'})

@app.route('/api/analytics')
@login_required
def get_analytics():
    # Get date range
    days = int(request.args.get('days', 7))
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days-1)
    
    # Total revenue
    orders = Order.query.filter(
        db.func.date(Order.created_at) >= start_date,
        db.func.date(Order.created_at) <= end_date,
        Order.status == 'completed'
    ).all()
    
    total_revenue = sum(float(order.total_amount) for order in orders)
    total_orders = len(orders)
    avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
    unique_customers = len(set(order.customer_id for order in orders))
    
    # Daily revenue data
    daily_revenue = {}
    current_date = start_date
    while current_date <= end_date:
        date_str = current_date.strftime('%d/%m/%Y')
        daily_revenue[date_str] = 0
        current_date += timedelta(days=1)
    
    for order in orders:
        date_str = order.created_at.strftime('%d/%m/%Y')
        daily_revenue[date_str] = daily_revenue.get(date_str, 0) + float(order.total_amount)
    
    # Orders by status (all orders, not just completed)
    all_orders = Order.query.filter(
        db.func.date(Order.created_at) >= start_date,
        db.func.date(Order.created_at) <= end_date
    ).all()
    
    status_counts = {
        'completed': len([o for o in all_orders if o.status == 'completed']),
        'preparing': len([o for o in all_orders if o.status == 'preparing']),
        'pending': len([o for o in all_orders if o.status == 'pending']),
        'cancelled': len([o for o in all_orders if o.status == 'cancelled'])
    }
    
    # Popular items
    popular_items = db.session.query(
        MenuItem.name,
        db.func.sum(OrderItem.quantity).label('total_sold')
    ).join(OrderItem).join(Order).filter(
        db.func.date(Order.created_at) >= start_date,
        db.func.date(Order.created_at) <= end_date,
        Order.status == 'completed'
    ).group_by(MenuItem.id, MenuItem.name).order_by(
        db.func.sum(OrderItem.quantity).desc()
    ).limit(5).all()
    
    popular_items_data = [{'name': item.name, 'sold': int(item.total_sold)} for item in popular_items]
    
    # Revenue by order type
    revenue_by_type = db.session.query(
        Order.order_type,
        db.func.sum(Order.total_amount).label('revenue')
    ).filter(
        db.func.date(Order.created_at) >= start_date,
        db.func.date(Order.created_at) <= end_date,
        Order.status == 'completed'
    ).group_by(Order.order_type).all()
    
    revenue_by_type_data = {item.order_type: float(item.revenue) for item in revenue_by_type}
    
    return jsonify({
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'avg_order_value': avg_order_value,
        'customers': unique_customers,
        'daily_revenue': daily_revenue,
        'orders_by_status': status_counts,
        'popular_items': popular_items_data,
        'revenue_by_type': revenue_by_type_data
    })

@app.route('/api/customers')
@login_required
def get_customers():
    customers = Customer.query.order_by(Customer.created_at.desc()).all()
    customers_data = []
    
    for customer in customers:
        # Count orders for each customer
        order_count = Order.query.filter_by(customer_id=customer.id).count()
        total_spent = db.session.query(db.func.sum(Order.total_amount)).filter(
            Order.customer_id == customer.id,
            Order.status == 'completed'
        ).scalar() or 0
        
        customers_data.append({
            'id': customer.id,
            'name': customer.name,
            'phone': customer.phone,
            'email': customer.email or 'N/A',
            'order_count': order_count,
            'total_spent': float(total_spent),
            'joined': customer.created_at.strftime('%d/%m/%Y')
        })
    
    return jsonify(customers_data)

@app.route('/api/reports/sales')
@login_required
def sales_report():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    if start_date:
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    else:
        start_date = datetime.now().date() - timedelta(days=30)
    
    if end_date:
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    else:
        end_date = datetime.now().date()
    
    orders = Order.query.filter(
        db.func.date(Order.created_at) >= start_date,
        db.func.date(Order.created_at) <= end_date,
        Order.status == 'completed'
    ).all()
    
    report_data = []
    for order in orders:
        report_data.append({
            'order_number': order.order_number,
            'customer_name': order.customer.name,
            'order_type': order.order_type,
            'total_amount': float(order.total_amount),
            'payment_method': order.payment_method,
            'date': order.created_at.strftime('%d/%m/%Y'),
            'time': order.created_at.strftime('%H:%M:%S')
        })
    
    return jsonify({
        'start_date': start_date.strftime('%d/%m/%Y'),
        'end_date': end_date.strftime('%d/%m/%Y'),
        'total_orders': len(orders),
        'total_revenue': sum(float(order.total_amount) for order in orders),
        'orders': report_data
    })

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return jsonify({'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500

# Database initialization function (not used in production with existing data)
def create_admin_user():
    """Create admin user if it doesn't exist"""
    admin = User.query.filter_by(email='admin@goldenfeast.com').first()
    if not admin:
        admin = User(
            email='admin@goldenfeast.com',
            password_hash=generate_password_hash('password'),
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()
        print("Admin user created successfully!")
    else:
        print("Admin user already exists!")

if __name__ == '__main__':
    with app.app_context():
        # Only create tables if they don't exist (be careful in production)
        db.create_all()
        
        # Create admin user if needed
        create_admin_user()
        
    print("Starting Flask application...")
    print("Database: MySQL")
    print("Admin login: admin@goldenfeast.com / password")
    print("Server running on: http://localhost:5000")
    
    app.run(debug=True, host='0.0.0.0', port=5000)