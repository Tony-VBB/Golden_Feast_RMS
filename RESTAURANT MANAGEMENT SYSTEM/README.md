# Golden Feast Restaurant Management System

A comprehensive restaurant management system built with Flask, SQLite, and modern web technologies.

## Features

- **Dynamic Dashboard** - Real-time analytics and statistics
- **Menu Management** - Add, edit, and manage menu items with categories
- **Order Management** - Complete order processing system
- **Inventory Management** - Track stock levels with automatic alerts
- **Staff Management** - Employee management with roles and status
- **Analytics** - Revenue tracking and performance metrics
- **User Authentication** - Secure login system

## Installation

1. **Clone or extract the project**
   ```bash
   cd golden-feast-restaurant-system
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Access the application**
   - Open your browser and go to `http://localhost:5000`
   - Login with: `admin@goldenfeast.com` / `password`

## Technology Stack

- **Backend**: Python 3.x, Flask, SQLAlchemy
- **Database**: SQLite
- **Frontend**: HTML5, CSS3, JavaScript (jQuery)
- **Authentication**: Flask-Login
- **Forms**: Flask-WTF, WTForms
- **Charts**: Chart.js

## Database Schema

The application automatically creates the following tables:
- Users (authentication)
- Menu Items (restaurant menu)
- Customers (customer information)
- Orders (order tracking)
- Order Items (order details)
- Inventory Items (stock management)
- Staff (employee management)

## Default Login

- **Email**: admin@goldenfeast.com
- **Password**: password

## Project Structure

```
golden-feast-restaurant-system/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── templates/            # HTML templates
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── menu.html
│   ├── orders.html
│   ├── inventory.html
│   ├── staff.html
│   ├── analytics.html
│   └── sidebar.html
└── static/              # Static files
    ├── css/
    │   └── main.css     # Application styles
    └── js/
        └── main.js      # JavaScript functionality
```

## Features Overview

### Dashboard
- Today's sales, orders, and customer statistics
- Real-time updates every 30 seconds
- Recent orders with status tracking

### Menu Management
- Add/edit menu items
- Category-based organization
- Availability toggle
- Featured items highlighting

### Order Management
- Create new orders with customer details
- Menu item selection with quantities
- Order status tracking
- Payment method recording

### Inventory Management
- Stock level monitoring
- Automatic low stock alerts
- Category-based organization
- Supplier information

### Staff Management
- Employee profiles with roles
- Salary and hire date tracking
- Active/inactive status management
- Role-based statistics

### Analytics
- Revenue tracking with date ranges
- Interactive charts and graphs
- Order status distribution
- Key performance indicators

## License

This project is open source and available under the MIT License.