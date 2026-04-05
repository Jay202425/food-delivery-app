import os
import secrets
from datetime import datetime, timedelta
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(32)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///fooddelivery.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ── Models ──────────────────────────────────────────────────────────────

class Restaurant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    cuisine = db.Column(db.String(50), nullable=False)
    rating = db.Column(db.Float, default=4.0)
    delivery_time = db.Column(db.String(20), default='30-45 min')
    delivery_fee = db.Column(db.Float, default=2.99)
    image = db.Column(db.String(200))
    items = db.relationship('MenuItem', backref='restaurant', lazy=True)

class MenuItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(300))
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50))
    image = db.Column(db.String(200))
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurant.id'), nullable=False)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100), nullable=False)
    customer_address = db.Column(db.String(300), nullable=False)
    customer_phone = db.Column(db.String(20), nullable=False)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurant.id'), nullable=False)
    total = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(30), default='Confirmed')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    estimated_delivery = db.Column(db.DateTime)
    items = db.relationship('OrderItem', backref='order', lazy=True)
    restaurant = db.relationship('Restaurant')

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    menu_item_id = db.Column(db.Integer, db.ForeignKey('menu_item.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    price = db.Column(db.Float, nullable=False)
    menu_item = db.relationship('MenuItem')

# ── Seed Data ───────────────────────────────────────────────────────────

def seed_database():
    if Restaurant.query.first():
        return

    restaurants = [
        Restaurant(name="Burger Palace", cuisine="American", rating=4.5,
                    delivery_time="25-35 min", delivery_fee=1.99,
                    image="https://images.unsplash.com/photo-1571091718767-18b5b1457add?w=400&h=300&fit=crop"),
        Restaurant(name="Pizza Roma", cuisine="Italian", rating=4.7,
                    delivery_time="30-40 min", delivery_fee=2.49,
                    image="https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=400&h=300&fit=crop"),
        Restaurant(name="Sushi Zen", cuisine="Japanese", rating=4.8,
                    delivery_time="35-45 min", delivery_fee=3.49,
                    image="https://images.unsplash.com/photo-1579871494447-9811cf80d66c?w=400&h=300&fit=crop"),
        Restaurant(name="Taco Fiesta", cuisine="Mexican", rating=4.3,
                    delivery_time="20-30 min", delivery_fee=1.49,
                    image="https://images.unsplash.com/photo-1565299585323-38d6b0865b47?w=400&h=300&fit=crop"),
        Restaurant(name="Dragon Wok", cuisine="Chinese", rating=4.4,
                    delivery_time="25-40 min", delivery_fee=2.99,
                    image="https://images.unsplash.com/photo-1525755662778-989d0524087e?w=400&h=300&fit=crop"),
        Restaurant(name="Curry House", cuisine="Indian", rating=4.6,
                    delivery_time="30-45 min", delivery_fee=2.49,
                    image="https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=400&h=300&fit=crop"),
    ]
    db.session.add_all(restaurants)
    db.session.flush()

    menu_items = [
        # Burger Palace
        MenuItem(name="Classic Cheeseburger", description="Juicy beef patty with cheddar, lettuce, tomato & pickles", price=9.99, category="Burgers", restaurant_id=1,
                 image="https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=300&h=200&fit=crop"),
        MenuItem(name="Bacon BBQ Burger", description="Smoky BBQ sauce, crispy bacon & onion rings", price=12.99, category="Burgers", restaurant_id=1,
                 image="https://images.unsplash.com/photo-1553979459-d2229ba7433b?w=300&h=200&fit=crop"),
        MenuItem(name="Crispy Chicken Sandwich", description="Breaded chicken breast with spicy mayo & coleslaw", price=10.99, category="Chicken", restaurant_id=1,
                 image="https://images.unsplash.com/photo-1606755962773-d324e0a13086?w=300&h=200&fit=crop"),
        MenuItem(name="Loaded Fries", description="Cheese, bacon bits, jalapeños & sour cream", price=7.49, category="Sides", restaurant_id=1,
                 image="https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=300&h=200&fit=crop"),
        MenuItem(name="Milkshake", description="Creamy vanilla, chocolate or strawberry", price=5.99, category="Drinks", restaurant_id=1,
                 image="https://images.unsplash.com/photo-1572490122747-3968b75cc699?w=300&h=200&fit=crop"),

        # Pizza Roma
        MenuItem(name="Margherita Pizza", description="San Marzano tomatoes, fresh mozzarella & basil", price=13.99, category="Pizza", restaurant_id=2,
                 image="https://images.unsplash.com/photo-1574071318508-1cdbab80d002?w=300&h=200&fit=crop"),
        MenuItem(name="Pepperoni Pizza", description="Classic pepperoni with mozzarella & tomato sauce", price=14.99, category="Pizza", restaurant_id=2,
                 image="https://images.unsplash.com/photo-1628840042765-356cda07504e?w=300&h=200&fit=crop"),
        MenuItem(name="Pasta Carbonara", description="Spaghetti with pancetta, egg, parmesan & pepper", price=12.49, category="Pasta", restaurant_id=2,
                 image="https://images.unsplash.com/photo-1612874742237-6526221588e3?w=300&h=200&fit=crop"),
        MenuItem(name="Garlic Bread", description="Toasted ciabatta with garlic butter & herbs", price=5.99, category="Sides", restaurant_id=2,
                 image="https://images.unsplash.com/photo-1619535860434-ba1d8fa12536?w=300&h=200&fit=crop"),
        MenuItem(name="Tiramisu", description="Classic Italian coffee-flavored dessert", price=7.99, category="Desserts", restaurant_id=2,
                 image="https://images.unsplash.com/photo-1571877227200-a0d98ea607e9?w=300&h=200&fit=crop"),

        # Sushi Zen
        MenuItem(name="Salmon Nigiri (6pc)", description="Fresh Atlantic salmon over seasoned rice", price=12.99, category="Nigiri", restaurant_id=3,
                 image="https://images.unsplash.com/photo-1617196034796-73dfa7b1fd56?w=300&h=200&fit=crop"),
        MenuItem(name="Dragon Roll", description="Shrimp tempura, avocado, eel & tobiko", price=15.99, category="Rolls", restaurant_id=3,
                 image="https://images.unsplash.com/photo-1579584425555-c3ce17fd4351?w=300&h=200&fit=crop"),
        MenuItem(name="Chicken Teriyaki", description="Grilled chicken with teriyaki glaze, rice & veggies", price=13.49, category="Entrees", restaurant_id=3,
                 image="https://images.unsplash.com/photo-1609183480237-ccfc3741a508?w=300&h=200&fit=crop"),
        MenuItem(name="Miso Soup", description="Traditional fermented soybean soup with tofu & seaweed", price=4.49, category="Soups", restaurant_id=3,
                 image="https://images.unsplash.com/photo-1607301405390-d831c242f59b?w=300&h=200&fit=crop"),
        MenuItem(name="Edamame", description="Steamed soybeans with sea salt", price=4.99, category="Sides", restaurant_id=3,
                 image="https://images.unsplash.com/photo-1564834744159-ff0ea41ba4b9?w=300&h=200&fit=crop"),

        # Taco Fiesta
        MenuItem(name="Street Tacos (3pc)", description="Corn tortillas with carne asada, onion & cilantro", price=9.99, category="Tacos", restaurant_id=4,
                 image="https://images.unsplash.com/photo-1551504734-5ee1c4a1479b?w=300&h=200&fit=crop"),
        MenuItem(name="Chicken Burrito", description="Flour tortilla stuffed with chicken, rice, beans & cheese", price=11.49, category="Burritos", restaurant_id=4,
                 image="https://images.unsplash.com/photo-1626700051175-6818013e1d4f?w=300&h=200&fit=crop"),
        MenuItem(name="Nachos Grande", description="Loaded with cheese, guacamole, sour cream & jalapeños", price=10.99, category="Sides", restaurant_id=4,
                 image="https://images.unsplash.com/photo-1513456852971-30c0b8199d4d?w=300&h=200&fit=crop"),
        MenuItem(name="Churros", description="Cinnamon sugar dusted with chocolate dipping sauce", price=5.99, category="Desserts", restaurant_id=4,
                 image="https://images.unsplash.com/photo-1624371414361-e670246e0b96?w=300&h=200&fit=crop"),
        MenuItem(name="Horchata", description="Sweet cinnamon rice milk beverage", price=3.99, category="Drinks", restaurant_id=4,
                 image="https://images.unsplash.com/photo-1634487426078-63b tried8e1e?w=300&h=200&fit=crop"),

        # Dragon Wok
        MenuItem(name="Kung Pao Chicken", description="Spicy stir-fried chicken with peanuts & peppers", price=12.99, category="Entrees", restaurant_id=5,
                 image="https://images.unsplash.com/photo-1525755662778-989d0524087e?w=300&h=200&fit=crop"),
        MenuItem(name="Beef Lo Mein", description="Egg noodles stir-fried with beef & vegetables", price=11.99, category="Noodles", restaurant_id=5,
                 image="https://images.unsplash.com/photo-1585032226651-759b368d7246?w=300&h=200&fit=crop"),
        MenuItem(name="Vegetable Spring Rolls (4pc)", description="Crispy rolls filled with cabbage, carrots & glass noodles", price=6.49, category="Appetizers", restaurant_id=5,
                 image="https://images.unsplash.com/photo-1548507200-e9c5a2e24768?w=300&h=200&fit=crop"),
        MenuItem(name="Fried Rice", description="Wok-fried rice with egg, peas, carrots & scallions", price=8.99, category="Rice", restaurant_id=5,
                 image="https://images.unsplash.com/photo-1603133872878-684f208fb84b?w=300&h=200&fit=crop"),
        MenuItem(name="Hot & Sour Soup", description="Spicy and tangy soup with tofu, mushrooms & bamboo", price=5.49, category="Soups", restaurant_id=5,
                 image="https://images.unsplash.com/photo-1547592166-23ac45744acd?w=300&h=200&fit=crop"),

        # Curry House
        MenuItem(name="Butter Chicken", description="Tender chicken in creamy tomato-butter sauce", price=14.49, category="Entrees", restaurant_id=6,
                 image="https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=300&h=200&fit=crop"),
        MenuItem(name="Lamb Biryani", description="Fragrant basmati rice layered with spiced lamb", price=15.99, category="Rice", restaurant_id=6,
                 image="https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?w=300&h=200&fit=crop"),
        MenuItem(name="Vegetable Samosas (4pc)", description="Crispy pastry filled with spiced potatoes & peas", price=6.99, category="Appetizers", restaurant_id=6,
                 image="https://images.unsplash.com/photo-1601050690597-df0568f70950?w=300&h=200&fit=crop"),
        MenuItem(name="Garlic Naan", description="Soft flatbread brushed with garlic butter", price=3.49, category="Breads", restaurant_id=6,
                 image="https://images.unsplash.com/photo-1599487488170-d11ec9c172f0?w=300&h=200&fit=crop"),
        MenuItem(name="Mango Lassi", description="Refreshing yogurt drink with alphonso mango", price=4.99, category="Drinks", restaurant_id=6,
                 image="https://images.unsplash.com/photo-1527661591475-527312dd65f5?w=300&h=200&fit=crop"),
    ]
    db.session.add_all(menu_items)
    db.session.commit()

# ── Routes ──────────────────────────────────────────────────────────────

@app.route('/')
def index():
    restaurants = Restaurant.query.all()
    return render_template('index.html', restaurants=restaurants)

@app.route('/restaurant/<int:restaurant_id>')
def restaurant_menu(restaurant_id):
    restaurant = Restaurant.query.get_or_404(restaurant_id)
    items = MenuItem.query.filter_by(restaurant_id=restaurant_id).all()
    categories = sorted(set(item.category for item in items))
    return render_template('menu.html', restaurant=restaurant, items=items, categories=categories)

@app.route('/api/cart', methods=['GET'])
def get_cart():
    cart = session.get('cart', {})
    items = []
    total = 0
    for item_id, qty in cart.items():
        menu_item = MenuItem.query.get(int(item_id))
        if menu_item:
            subtotal = menu_item.price * qty
            total += subtotal
            items.append({
                'id': menu_item.id,
                'name': menu_item.name,
                'price': menu_item.price,
                'quantity': qty,
                'subtotal': round(subtotal, 2),
                'restaurant_id': menu_item.restaurant_id
            })
    return jsonify({'items': items, 'total': round(total, 2), 'count': sum(cart.values())})

@app.route('/api/cart/add', methods=['POST'])
def add_to_cart():
    data = request.get_json()
    item_id = str(data.get('item_id'))
    menu_item = MenuItem.query.get(int(item_id))
    if not menu_item:
        return jsonify({'error': 'Item not found'}), 404

    cart = session.get('cart', {})

    # Ensure all items in cart are from same restaurant
    if cart:
        existing_item_id = next(iter(cart))
        existing_item = MenuItem.query.get(int(existing_item_id))
        if existing_item and existing_item.restaurant_id != menu_item.restaurant_id:
            return jsonify({'error': 'You can only order from one restaurant at a time. Clear your cart first.'}), 400

    cart[item_id] = cart.get(item_id, 0) + 1
    session['cart'] = cart
    return jsonify({'success': True, 'count': sum(cart.values())})

@app.route('/api/cart/update', methods=['POST'])
def update_cart():
    data = request.get_json()
    item_id = str(data.get('item_id'))
    quantity = data.get('quantity', 0)
    cart = session.get('cart', {})
    if quantity <= 0:
        cart.pop(item_id, None)
    else:
        cart[item_id] = quantity
    session['cart'] = cart
    return jsonify({'success': True})

@app.route('/api/cart/clear', methods=['POST'])
def clear_cart():
    session.pop('cart', None)
    return jsonify({'success': True})

@app.route('/checkout')
def checkout():
    cart = session.get('cart', {})
    if not cart:
        return redirect(url_for('index'))
    items = []
    total = 0
    restaurant = None
    for item_id, qty in cart.items():
        menu_item = MenuItem.query.get(int(item_id))
        if menu_item:
            if not restaurant:
                restaurant = menu_item.restaurant
            subtotal = menu_item.price * qty
            total += subtotal
            items.append({'item': menu_item, 'quantity': qty, 'subtotal': round(subtotal, 2)})
    delivery_fee = restaurant.delivery_fee if restaurant else 0
    return render_template('checkout.html', items=items, total=round(total, 2),
                           delivery_fee=delivery_fee, grand_total=round(total + delivery_fee, 2),
                           restaurant=restaurant)

@app.route('/api/order', methods=['POST'])
def place_order():
    data = request.get_json()
    cart = session.get('cart', {})
    if not cart:
        return jsonify({'error': 'Cart is empty'}), 400

    name = data.get('name', '').strip()
    address = data.get('address', '').strip()
    phone = data.get('phone', '').strip()

    if not all([name, address, phone]):
        return jsonify({'error': 'All fields are required'}), 400

    first_item = MenuItem.query.get(int(next(iter(cart))))
    restaurant = first_item.restaurant

    total = sum(MenuItem.query.get(int(iid)).price * qty for iid, qty in cart.items())
    grand_total = total + restaurant.delivery_fee

    order = Order(
        customer_name=name,
        customer_address=address,
        customer_phone=phone,
        restaurant_id=restaurant.id,
        total=round(grand_total, 2),
        status='Confirmed',
        estimated_delivery=datetime.utcnow() + timedelta(minutes=40)
    )
    db.session.add(order)
    db.session.flush()

    for item_id, qty in cart.items():
        menu_item = MenuItem.query.get(int(item_id))
        order_item = OrderItem(order_id=order.id, menu_item_id=menu_item.id,
                               quantity=qty, price=menu_item.price)
        db.session.add(order_item)

    db.session.commit()
    session.pop('cart', None)
    return jsonify({'success': True, 'order_id': order.id})

@app.route('/order/<int:order_id>')
def order_confirmation(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('order.html', order=order)

@app.route('/track/<int:order_id>')
def track_order(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('track.html', order=order)

# ── Run ─────────────────────────────────────────────────────────────────

with app.app_context():
    db.create_all()
    seed_database()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
