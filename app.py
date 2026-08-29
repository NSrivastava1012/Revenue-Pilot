from flask import (
    Flask,
    request,
    jsonify,
    session,
    render_template,
    redirect
)

from dotenv import load_dotenv
import os

from extensions import db


load_dotenv()


def create_app():

    app = Flask(__name__)

    # -------------------------------------------------
    # Flask configuration
    # -------------------------------------------------

    app.config["SECRET_KEY"] = os.getenv(
        "FLASK_SECRET_KEY",
        "dev-secret-key"
    )

    # Database configuration
    app.config["SQLALCHEMY_DATABASE_URI"] = (
        "sqlite:///revenuepilot.db"
    )

    app.config[
        "SQLALCHEMY_TRACK_MODIFICATIONS"
    ] = False

    # Initialize database
    db.init_app(app)

    # -------------------------------------------------
    # Import models
    # -------------------------------------------------

    from models.product import Product
    from models.cart import CartItem
    from models.order import Order, OrderItem

    # -------------------------------------------------
    # HOME
    # -------------------------------------------------

    @app.route("/")
    def home():

        from services.tools import view_cart

        user_id = 1
        session["user_id"] = user_id

        cart_data = view_cart(user_id)

        cart_count = sum(
            item["quantity"]
            for item in cart_data.get("items", [])
        )

        cart_total = cart_data.get("total", 0)

        return render_template(
            "index.html",
            products=Product.query.all(),
            cart_count=cart_count,
            cart_total=cart_total
        )

    # -------------------------------------------------
    # ORDERS
    # -------------------------------------------------

    @app.route("/orders")
    def orders():

        from models.order import Order

        user_id = 1
        session["user_id"] = user_id

        user_orders = (
            Order.query
            .filter_by(
                user_id=user_id
            )
            .order_by(
                Order.created_at.desc()
            )
            .all()
        )

        return render_template(
            "orders.html",
            orders=user_orders
        )

    # -------------------------------------------------
    # PRODUCTS API
    # -------------------------------------------------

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

    # -------------------------------------------------
    # AI CHAT
    # -------------------------------------------------

    @app.route(
        "/chat",
        methods=["POST"]
    )
    def chat():

        from services.ai_service import run_agent

        data = request.get_json(
            silent=True
        ) or {}

        user_message = data.get(
            "message",
            ""
        ).strip()

        if not user_message:

            return jsonify({
                "success": False,
                "message": "Please enter a message."
            }), 400

        # -------------------------------------------------
        # IMPORTANT:
        # No login system yet.
        # Always use the same demo user.
        # -------------------------------------------------

        user_id = 1
        session["user_id"] = user_id

        try:

            result = run_agent(
                user_message,
                user_id=user_id
            )

            return jsonify(result)

        except Exception as e:

            import traceback

            traceback.print_exc()

            return jsonify({
                "success": False,
                "message": (
                    "Something went wrong while "
                    "processing your request."
                )
            }), 500

    # -------------------------------------------------
    # CART
    # -------------------------------------------------

    @app.route("/cart")
    def cart():

        from services.tools import view_cart

        user_id = 1
        session["user_id"] = user_id

        cart_data = view_cart(
            user_id
        )

        items = []

        for item in cart_data.get(
            "items",
            []
        ):

            items.append({

                "product": {
                    "id": item["product_id"],
                    "name": item["name"],
                    "price": item["price"]
                },

                "quantity": item["quantity"],

                "subtotal": item["subtotal"]
            })

        return render_template(
            "cart.html",
            items=items,
            total=cart_data.get(
                "total",
                0
            )
        )

    # -------------------------------------------------
    # UPDATE CART QUANTITY
    # -------------------------------------------------

    @app.route(
        "/cart/update",
        methods=["POST"]
    )
    def update_cart():

        from services.tools import (
            update_cart_quantity
        )

        user_id = 1
        session["user_id"] = user_id

        data = request.get_json(
            silent=True
        ) or {}

        product_id = data.get(
            "product_id"
        )

        quantity = data.get(
            "quantity"
        )

        try:

            product_id = int(
                product_id
            )

            quantity = int(
                quantity
            )

        except (
            TypeError,
            ValueError
        ):

            return jsonify({
                "success": False,
                "message": (
                    "Invalid product or quantity."
                )
            }), 400

        result = update_cart_quantity(
            user_id,
            product_id,
            quantity
        )

        return jsonify(result)

    # -------------------------------------------------
    # CHECKOUT
    # -------------------------------------------------

    @app.route("/checkout")
    def checkout():

        from services.tools import view_cart

        user_id = 1
        session["user_id"] = user_id

        cart_data = view_cart(
            user_id
        )

        if not cart_data.get("items"):

            return redirect(
                "/cart"
            )

        return render_template(
            "checkout.html",
            items=cart_data["items"],
            total=cart_data["total"]
        )

    # -------------------------------------------------
    # PLACE ORDER
    # -------------------------------------------------

    @app.route(
        "/checkout/place-order",
        methods=["POST"]
    )
    def place_order():

        from services.tools import create_order

        user_id = 1
        session["user_id"] = user_id

        result = create_order(
            user_id
        )

        return jsonify(result)

    # -------------------------------------------------
    # ORDER SUCCESS
    # -------------------------------------------------

    @app.route(
        "/order/<int:order_id>"
    )
    def order_success(
        order_id
    ):

        from models.order import Order

        user_id = 1
        session["user_id"] = user_id

        order = (
            Order.query
            .filter_by(
                id=order_id,
                user_id=user_id
            )
            .first()
        )

        if not order:

            return (
                "Order not found",
                404
            )

        return render_template(
            "order_success.html",
            order=order
        )

    # -------------------------------------------------
    # CREATE DATABASE TABLES
    # -------------------------------------------------

    with app.app_context():

        db.create_all()

    # -------------------------------------------------
    # Return application
    # -------------------------------------------------

    return app


# -----------------------------------------------------
# Create Flask application
# -----------------------------------------------------

app = create_app()


# -----------------------------------------------------
# Run application
# -----------------------------------------------------

if __name__ == "__main__":

    app.run(
        debug=True
    )