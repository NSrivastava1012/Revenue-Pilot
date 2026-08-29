from app import app
from extensions import db
from models.product import Product


products = [

    Product(
        name="Stride X1 Running Shoes",
        description="Lightweight running shoes designed for daily training and jogging.",
        category="Running",
        price=3499,
        stock=25,
        tags="running, shoes, lightweight, sports, jogging"
    ),

    Product(
        name="Performance Running Socks",
        description="Breathable and sweat-resistant socks designed for running and workouts.",
        category="Running",
        price=499,
        stock=50,
        tags="running, socks, sports, breathable, workout"
    ),

    Product(
        name="AeroFit Running T-Shirt",
        description="Lightweight moisture-wicking t-shirt for running and gym workouts.",
        category="Running",
        price=999,
        stock=30,
        tags="running, t-shirt, sports, gym, workout"
    ),

    Product(
        name="FitTrack Smart Watch",
        description="Fitness smartwatch with heart-rate tracking, step counting and workout tracking.",
        category="Fitness",
        price=2999,
        stock=15,
        tags="fitness, smartwatch, health, tracking, workout"
    ),

    Product(
        name="HydroMax Sports Bottle",
        description="750ml reusable sports bottle suitable for running, gym and outdoor activities.",
        category="Fitness",
        price=699,
        stock=40,
        tags="bottle, sports, gym, running, hydration"
    ),

    Product(
        name="PowerGrip Gym Gloves",
        description="Durable workout gloves with a comfortable grip for weight training.",
        category="Gym",
        price=799,
        stock=20,
        tags="gym, gloves, workout, weightlifting, fitness"
    )
]


with app.app_context():

    if Product.query.count() == 0:

        db.session.add_all(products)
        db.session.commit()

        print("Products added successfully!")

    else:

        print("Products already exist.")