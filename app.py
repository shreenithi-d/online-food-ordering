
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
from models import db, User, Restaurant, Category, Food, CartItem, Order, OrderItem
app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
with app.app_context():
    db.create_all()
def current_user():
    uid = session.get("user_id")
    return User.query.get(uid) if uid else None
@app.route("/")
def index():
    return redirect(url_for("dashboard"))
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        email = request.form["email"]
        if User.query.filter_by(email=email).first():
            flash("Email already exists","danger")
            return redirect(url_for("register"))
        user = User(
            name=request.form["name"],
            email=email,
            password=generate_password_hash(request.form["password"]),
            role=request.form["role"]
        )
        db.session.add(user)
        db.session.commit()
        if user.role == "owner":
            r = Restaurant(
                owner_id=user.id,
                name=f"{user.name}'s Restaurant",
                description="Restaurant Description",
                address="Address",
                image="https://images.unsplash.com/photo-1517248135467-4c7edcad34c4"
            )
            db.session.add(r)
            db.session.commit()
        flash("Registration successful","success")
        return redirect(url_for("login"))
    return render_template("register.html")
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(email=request.form["email"]).first()
        if user and check_password_hash(user.password, request.form["password"]):
            session["user_id"] = user.id
            session["user_name"] = user.name
            session["role"] = user.role
            if user.role == "owner":
                return redirect(url_for("owner_dashboard"))
            return redirect(url_for("dashboard"))
        flash("Invalid credentials","danger")
    return render_template("login.html")
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))
@app.route("/dashboard")
def dashboard():
    categories = Category.query.all()
    restaurants = Restaurant.query.limit(20).all()
    foods = Food.query.limit(20).all()
    return render_template("dashboard.html",
                           categories=categories,
                           restaurants=restaurants,
                           foods=foods)
@app.route("/categories")
def categories():
    categories = Category.query.all()
    return render_template(
        "categories.html",
        categories=categories
    )
@app.route("/category/<int:category_id>")
def category_foods(category_id):
    category = Category.query.get_or_404(category_id)
    page = request.args.get("page",1,type=int)
    foods = Food.query.filter_by(category_id=category_id).paginate(page=page, per_page=20)
    return render_template("categories_foods.html", category=category, foods=foods)
@app.route("/restaurants")
def restaurants():
    page = request.args.get("page",1,type=int)
    restaurants = Restaurant.query.paginate(page=page, per_page=12)
    return render_template("restaurants.html", restaurants=restaurants)
@app.route("/restaurant/<int:restaurant_id>")
def restaurant_profile(restaurant_id):
    restaurant = Restaurant.query.get_or_404(restaurant_id)
    page = request.args.get("page",1,type=int)
    foods = Food.query.filter_by(restaurant_id=restaurant_id).paginate(page=page, per_page=12)
    return render_template("restaurant_profile.html", restaurant=restaurant, foods=foods)
@app.route("/food/<int:food_id>")
def food_details(food_id):
    food = Food.query.get_or_404(food_id)
    similar_foods = Food.query.filter(
        Food.category_id == food.category_id,
        Food.id != food.id
    ).limit(4).all()
    return render_template("food_details.html", food=food, similar_foods=similar_foods)
@app.route("/add_to_cart/<int:food_id>", methods=["POST"])
def add_to_cart(food_id):
    if not current_user():
        return redirect(url_for("login"))
    qty = int(request.form.get("quantity",1))
    item = CartItem(user_id=session["user_id"], food_id=food_id, quantity=qty)
    db.session.add(item)
    db.session.commit()
    return redirect(url_for("cart"))
@app.route("/cart")
def cart():
    if not current_user():
        return redirect(url_for("login"))
    items = CartItem.query.filter_by(user_id=session["user_id"]).all()
    total_amount = sum(i.food.price * i.quantity for i in items)
    return render_template("cart.html", cart_items=items, total_amount=total_amount)
@app.route("/update_cart/<int:item_id>", methods=["POST"])
def update_cart(item_id):
    item = CartItem.query.get_or_404(item_id)
    item.quantity = int(request.form["quantity"])
    db.session.commit()
    return redirect(url_for("cart"))
@app.route("/remove_cart_item/<int:item_id>")
def remove_cart_item(item_id):
    item = CartItem.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    return redirect(url_for("cart"))
@app.route("/place_order", methods=["POST"])
def place_order():
    items = CartItem.query.filter_by(user_id=session["user_id"]).all()
    total = sum(i.food.price * i.quantity for i in items)
    order = Order(user_id=session["user_id"], total_amount=total)
    db.session.add(order)
    db.session.flush()
    for i in items:
        db.session.add(OrderItem(
            order_id=order.id,
            food_id=i.food_id,
            quantity=i.quantity,
            price=i.food.price
        ))
        db.session.delete(i)

    db.session.commit()
    return redirect(url_for("orders"))
@app.route("/orders")
def orders():
    orders = Order.query.filter_by(user_id=session["user_id"]).order_by(Order.id.desc()).all()
    return render_template("orders.html", orders=orders)
@app.route("/profile")
def profile():
    return render_template("profile.html", user=current_user())
@app.route("/owner/dashboard")
def owner_dashboard():
    user = current_user()
    restaurant = Restaurant.query.filter_by(owner_id=user.id).first()
    foods = Food.query.filter_by(restaurant_id=restaurant.id).count() if restaurant else 0
    return render_template(
        "owner_dashboard.html",
        restaurant=restaurant,
        total_foods=foods,
        total_orders=Order.query.count(),
        pending_orders=Order.query.filter_by(status="Pending").count(),
        recent_orders=Order.query.order_by(Order.id.desc()).limit(10).all()
    )
@app.route("/owner/manage-foods")
def manage_foods():
    restaurant = Restaurant.query.filter_by(owner_id=session["user_id"]).first()
    page = request.args.get("page",1,type=int)
    foods = Food.query.filter_by(restaurant_id=restaurant.id).paginate(page=page, per_page=20)
    return render_template("manage_foods.html", foods=foods)
@app.route("/owner/add-food", methods=["GET","POST"])
def add_food():
    restaurant = Restaurant.query.filter_by(owner_id=session["user_id"]).first()
    if request.method == "POST":
        food = Food(
            restaurant_id=restaurant.id,
            category_id=request.form["category_id"],
            name=request.form["name"],
            description=request.form["description"],
            price=float(request.form["price"]),
            image=request.form["image"],
            rating=float(request.form.get("rating",4))
        )
        db.session.add(food)
        db.session.commit()
        return redirect(url_for("manage_foods"))
    return render_template("add_food.html", categories=Category.query.all())
if __name__ == "__main__":
    app.run(debug=True)
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)