// Application State
let currentUser = null;
let menuItems = [
    {
        id: 1,
        name: "Zinger Burger",
        description: "Spicy chicken burger with fries",
        price: 15.99,
        prepTime: 20,
        category: "main",
        available: true,
        featured: true
    },
    {
        id: 2,
        name: "Grilled Chicken",
        description: "Tender grilled chicken breast with vegetables",
        price: 18.99,
        prepTime: 25,
        category: "main",
        available: true,
        featured: false
    },
    {
        id: 3,
        name: "Fresh Orange Juice",
        description: "Freshly squeezed orange juice",
        price: 4.99,
        prepTime: 5,
        category: "beverages",
        available: true,
        featured: false
    },
    {
        id: 4,
        name: "Chocolate Cake",
        description: "Rich chocolate cake with vanilla ice cream",
        price: 7.99,
        prepTime: 10,
        category: "desserts",
        available: true,
        featured: true
    },
    {
        id: 5,
        name: "Ice Cream Sundae",
        description: "Three scoops with toppings",
        price: 5.99,
        prepTime: 5,
        category: "desserts",
        available: true,
        featured: false
    },
    {
        id: 6,
        name: "Chicken Wings",
        description: "Crispy chicken wings with spicy sauce",
        price: 12.99,
        prepTime: 15,
        category: "appetizers",
        available: true,
        featured: true
    }
];

let orders = [
    {
        id: "ORD-871883",
        customer: { name: "karthik", phone: "2222222222" },
        type: "dine-in",
        table: "Table 23",
        amount: 200.00,
        status: "completed",
        payment: "pending",
        time: "14/08/2025, 13:37:52",
        items: ["1x chicken biryani"]
    },
    {
        id: "ORD-380912",
        customer: { name: "kedar", phone: "1111111111" },
        type: "dine-in",
        table: "Table 1",
        amount: 329.90,
        status: "completed",
        payment: "pending",
        time: "14/08/2025, 12:39:41",
        items: ["10x Chicken Wings", "1x chicken biryani"]
    }
];

// DOM Elements
const loginModal = document.getElementById('loginModal');
const loginForm = document.getElementById('loginForm');
const app = document.getElementById('app');
const navLinks = document.querySelectorAll('.nav-link');
const pages = document.querySelectorAll('.page');
const logoutBtn = document.getElementById('logoutBtn');
const addItemBtn = document.getElementById('addItemBtn');
const addItemModal = document.getElementById('addItemModal');
const addItemForm = document.getElementById('addItemForm');
const closeAddItemModal = document.getElementById('closeAddItemModal');
const cancelAddItem = document.getElementById('cancelAddItem');
const menuGrid = document.getElementById('menuGrid');
const menuSearch = document.getElementById('menuSearch');
const categoryTabs = document.querySelectorAll('.tab-btn');
const ordersTableBody = document.getElementById('ordersTableBody');

// Initialize Application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    // Check if user is logged in
    const savedUser = localStorage.getItem('currentUser');
    if (savedUser) {
        currentUser = JSON.parse(savedUser);
        showApp();
    } else {
        showLogin();
    }

    // Event Listeners
    loginForm.addEventListener('submit', handleLogin);
    logoutBtn.addEventListener('click', handleLogout);
    
    // Navigation
    navLinks.forEach(link => {
        link.addEventListener('click', handleNavigation);
    });

    // Menu Management
    addItemBtn.addEventListener('click', () => showModal(addItemModal));
    closeAddItemModal.addEventListener('click', () => hideModal(addItemModal));
    cancelAddItem.addEventListener('click', () => hideModal(addItemModal));
    addItemForm.addEventListener('submit', handleAddItem);
    menuSearch.addEventListener('input', handleMenuSearch);
    
    categoryTabs.forEach(tab => {
        tab.addEventListener('click', handleCategoryFilter);
    });

    // Initialize content
    renderMenuItems();
    renderOrders();
}

// Authentication
function handleLogin(e) {
    e.preventDefault();
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;

    // Simple authentication (in real app, this would be server-side)
    if (email === 'admin@goldenfeast.com' && password === 'password') {
        currentUser = { email, role: 'admin' };
        localStorage.setItem('currentUser', JSON.stringify(currentUser));
        showApp();
    } else {
        alert('Invalid credentials. Use admin@goldenfeast.com / password');
    }
}

function handleLogout() {
    currentUser = null;
    localStorage.removeItem('currentUser');
    showLogin();
}

function showLogin() {
    loginModal.classList.add('active');
    app.style.display = 'none';
}

function showApp() {
    loginModal.classList.remove('active');
    app.style.display = 'flex';
}

// Navigation
function handleNavigation(e) {
    e.preventDefault();
    const targetPage = e.currentTarget.dataset.page;
    
    // Update active nav link
    navLinks.forEach(link => link.classList.remove('active'));
    e.currentTarget.classList.add('active');
    
    // Show target page
    pages.forEach(page => page.classList.remove('active'));
    document.getElementById(targetPage).classList.add('active');
}

// Modal Management
function showModal(modal) {
    modal.classList.add('active');
    document.body.style.overflow = 'hidden';
}

function hideModal(modal) {
    modal.classList.remove('active');
    document.body.style.overflow = 'auto';
}

// Menu Management
function renderMenuItems(filter = 'all', searchTerm = '') {
    let filteredItems = menuItems;
    
    // Apply category filter
    if (filter !== 'all') {
        filteredItems = filteredItems.filter(item => item.category === filter);
    }
    
    // Apply search filter
    if (searchTerm) {
        filteredItems = filteredItems.filter(item => 
            item.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
            item.description.toLowerCase().includes(searchTerm.toLowerCase())
        );
    }
    
    menuGrid.innerHTML = filteredItems.map(item => `
        <div class="menu-item">
            <div class="menu-item-header">
                <div class="menu-item-title">
                    <h3>${item.name}</h3>
                    ${item.featured ? '<span class="featured-badge">Featured</span>' : ''}
                </div>
                <p class="menu-item-description">${item.description}</p>
            </div>
            <div class="menu-item-footer">
                <div class="menu-item-price">
                    <span class="price">₹ ${item.price}</span>
                    <span class="prep-time">
                        <i class="fas fa-clock"></i> ${item.prepTime} min
                    </span>
                </div>
                <div class="menu-item-actions">
                    <button class="btn btn-small ${item.available ? 'btn-success' : 'btn-secondary'}" 
                            onclick="toggleAvailability(${item.id})">
                        ${item.available ? 'Available' : 'Unavailable'}
                    </button>
                    <button class="btn btn-small btn-secondary" onclick="editMenuItem(${item.id})">
                        Edit
                    </button>
                </div>
            </div>
        </div>
    `).join('');
}

function handleAddItem(e) {
    e.preventDefault();
    
    const newItem = {
        id: Date.now(),
        name: document.getElementById('itemName').value,
        description: document.getElementById('itemDescription').value,
        price: parseFloat(document.getElementById('itemPrice').value),
        prepTime: parseInt(document.getElementById('prepTime').value),
        category: document.getElementById('itemCategory').value,
        available: document.getElementById('itemAvailable').checked,
        featured: document.getElementById('itemFeatured').checked
    };
    
    menuItems.push(newItem);
    renderMenuItems();
    hideModal(addItemModal);
    addItemForm.reset();
    
    // Show success message
    showNotification('Menu item added successfully!', 'success');
}

function handleMenuSearch(e) {
    const searchTerm = e.target.value;
    const activeCategory = document.querySelector('.tab-btn.active').dataset.category;
    renderMenuItems(activeCategory, searchTerm);
}

function handleCategoryFilter(e) {
    const category = e.target.dataset.category;
    
    // Update active tab
    categoryTabs.forEach(tab => tab.classList.remove('active'));
    e.target.classList.add('active');
    
    // Filter menu items
    const searchTerm = menuSearch.value;
    renderMenuItems(category, searchTerm);
}

function toggleAvailability(itemId) {
    const item = menuItems.find(item => item.id === itemId);
    if (item) {
        item.available = !item.available;
        renderMenuItems();
        showNotification(`${item.name} is now ${item.available ? 'available' : 'unavailable'}`, 'info');
    }
}

function editMenuItem(itemId) {
    // This would open an edit modal in a real application
    showNotification('Edit functionality coming soon!', 'info');
}

// Orders Management
function renderOrders() {
    ordersTableBody.innerHTML = orders.map(order => `
        <tr>
            <td><strong>${order.id}</strong></td>
            <td>
                <div class="customer-info">
                    <span class="customer-name">${order.customer.name}</span>
                    <span class="customer-phone">${order.customer.phone}</span>
                </div>
            </td>
            <td><span class="order-type">${order.type}</span></td>
            <td><span class="table-number">${order.table}</span></td>
            <td><span class="order-amount">₹${order.amount.toFixed(2)}</span></td>
            <td><span class="status-badge ${order.status}">${order.status}</span></td>
            <td><span class="payment-status ${order.payment}">${order.payment}</span></td>
            <td><span class="order-time">${order.time}</span></td>
            <td>
                <div class="actions-dropdown">
                    <button class="dropdown-btn">${order.status} <i class="fas fa-chevron-down"></i></button>
                </div>
            </td>
        </tr>
    `).join('');
}

// Utility Functions
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
        <span>${message}</span>
    `;
    
    // Add styles
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : '#3b82f6'};
        color: white;
        padding: 16px 20px;
        border-radius: 8px;
        display: flex;
        align-items: center;
        gap: 12px;
        z-index: 1001;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        transform: translateX(100%);
        transition: transform 0.3s ease;
    `;
    
    document.body.appendChild(notification);
    
    // Animate in
    setTimeout(() => {
        notification.style.transform = 'translateX(0)';
    }, 100);
    
    // Remove after 3 seconds
    setTimeout(() => {
        notification.style.transform = 'translateX(100%)';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 3000);
}

// Real-time updates simulation
function simulateRealTimeUpdates() {
    setInterval(() => {
        // Update dashboard stats randomly
        const salesElement = document.querySelector('.stat-value');
        if (salesElement && Math.random() > 0.7) {
            const currentSales = parseFloat(salesElement.textContent.replace('₹', '').replace(',', ''));
            const newSales = currentSales + Math.floor(Math.random() * 50) + 10;
            salesElement.textContent = `₹${newSales.toLocaleString()}`;
        }
    }, 10000);
}

// Start real-time updates when app loads
setTimeout(simulateRealTimeUpdates, 5000);