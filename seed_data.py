from random import randint, uniform, choice
from faker import Faker
from app import app
from models import (
    db,
    User,
    Restaurant,
    Category,
    Food
)
fake = Faker()
FOOD_IMAGES = [
    "https://images.unsplash.com/photo-1513104890138-7c749659a591",
    "https://images.unsplash.com/photo-1565299624946-b28f40a0ae38",
    "https://images.unsplash.com/photo-1550547660-d9450f859349",
    "https://images.unsplash.com/photo-1504674900247-0877df9cc836",
    "https://images.unsplash.com/photo-1546069901-ba9599a7e63c",
    "https://images.unsplash.com/photo-1555939594-58d7cb561ad1"
]
CATEGORY_NAMES = [
    "Pizza",
    "Burger",
    "Biryani",
    "Chinese",
    "South Indian",
    "North Indian",
    "Desserts",
    "Ice Cream",
    "Drinks",
    "Juices",
    "Sandwich",
    "Pasta",
    "Fried Rice",
    "Chicken",
    "Seafood",
    "Veg Meals",
    "Non Veg Meals",
    "Snacks",
    "Cakes",
    "Coffee"
]
with app.app_context():
    print("Creating Categories...")
    categories = []
    for name in CATEGORY_NAMES:
        category = Category(name=name)
        db.session.add(category)
        categories.append(category)
    db.session.commit()
    print("Creating Restaurant Owners...")
    owners = []
    for i in range(500):
        owner = User(
            name=fake.name(),
            email=f"owner{i}@food.com",
            password="123456",
            role="owner"
        )
        db.session.add(owner)
        owners.append(owner)
    db.session.commit()
    print("Creating Restaurants...")
    restaurants = []
    for i in range(500):
        restaurant = Restaurant(
            owner_id=owners[i].id,
            name=fake.company(),
            description=fake.text(max_nb_chars=200),
            address=fake.address(),
            image=choice(FOOD_IMAGES),
            rating=round(uniform(3.5, 5.0), 1)
        )
        db.session.add(restaurant)
        restaurants.append(restaurant)
    db.session.commit()
    print("Creating Foods...")
    foods = []
    for i in range(10000):
        food = Food(
            restaurant_id=choice(restaurants).id,
            category_id=choice(categories).id,
            name=fake.word().title() + " Special",
            description=fake.text(max_nb_chars=150),
            price=randint(50, 600),
            image=choice(FOOD_IMAGES),
            rating=round(uniform(3.5, 5.0), 1)
        )
        foods.append(food)
        if len(foods) >= 500:
            db.session.bulk_save_objects(foods)
            db.session.commit()
            foods = []
            print(f"Inserted {i + 1} foods")
    if foods:
        db.session.bulk_save_objects(foods)
        db.session.commit()
    print("Dummy data inserted successfully.")