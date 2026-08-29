from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import os

from extensions import db

load_dotenv()


def create_app():

    app = Flask(__name__)

    # Flask configuration
    app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY")

    # Database configuration
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///revenuepilot.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Initialize database
    db.init_app(app)

    # Import models
    from models.product import Product

    # -------------------------
    # HOME
    # -------------------------

    @app.route("/")
    def home():

        products = Product.query.all()

        return render_template(
            "index.html",
            products=products
        )

    # -------------------------
    # PRODUCTS API
    # -------------------------

    @app.route("/products")
    def products():

        products = Product.query.all()

        result = []

        for product in products:

            result.append({
                "id": product.id,
                "name": product.name,
                "price": product.price,
                "stock": product.stock,
                "category": product.category
            })

        return jsonify(result)

    # -------------------------
    # AI CHAT
    # -------------------------

    @app.route("/chat", methods=["POST"])
    def chat():

        from services.ai_service import run_agent

        data = request.get_json()

        user_message = data.get(
            "message",
            ""
        ).strip()

        if not user_message:

            return jsonify({
                "success": False,
                "message": "Please enter a message."
            }), 400

        try:

            result = run_agent(
                user_message
            )

            return jsonify(result)

        except Exception as e:

            print("Agent error:", e)

            return jsonify({
                "success": False,
                "message": "Something went wrong while processing your request."
            }), 500

    # -------------------------
    # CREATE DATABASE TABLES
    # -------------------------

    with app.app_context():

        db.create_all()

    # VERY IMPORTANT
    return app


# Create Flask application
app = create_app()


# Run application
if __name__ == "__main__":

    app.run(
        debug=True
    )