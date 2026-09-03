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
import time
import razorpay
from extensions import db


load_dotenv()

razorpay_client = razorpay.Client(
    auth=(
        os.getenv("RAZORPAY_KEY_ID"),
        os.getenv("RAZORPAY_KEY_SECRET")
    )
)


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

    @app.route("/chat", methods=["POST"])
    def chat():

        from services.ai_service import run_agent
        from services.tools import view_cart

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

            # Run AI shopping agent
            result = run_agent(
                user_message,
                user_id=user_id
            )

            # -------------------------------------------------
            # Get latest cart from DATABASE
            # -------------------------------------------------

            cart_result = view_cart(user_id)

            cart_count = 0
            cart_total = 0
            cart_items = []

            if cart_result.get("success"):

                cart_count = cart_result.get(
                    "cart_count",
                    0
                )

                cart_total = cart_result.get(
                    "total",
                    0
                )

                cart_items = cart_result.get(
                    "items",
                    []
                )

            # -------------------------------------------------
            # Add latest cart information to AI response
            # -------------------------------------------------

            result["cart_count"] = cart_count
            result["cart_total"] = cart_total
            result["cart_items"] = cart_items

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
    # ADD PRODUCT TO CART
    # -------------------------------------------------

    @app.route("/cart/add",methods=["POST"])
    def add_product_to_cart():

        from services.tools import (
            add_to_cart,
            view_cart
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
            "quantity",
        1
        )

        try:

            product_id = int(product_id)
            quantity = int(quantity)

        except (
            TypeError,
            ValueError
        ):

            return jsonify({
                "success": False,
                "message": "Invalid product or quantity."
            }), 400

        if quantity < 1:
            return jsonify({
                "success": False,
                "message": "Quantity must be at least 1."
            }), 400

        result = add_to_cart(
            user_id,
            product_id,
            quantity
        )

        if not result.get("success"):
            return jsonify(result)

        # Get latest cart from database
        cart_result = view_cart(user_id)

        return jsonify({
            "success": True,
            "message": result.get(
                "message",
                "Product added to cart."
            ),
            "cart_count": cart_result.get(
                "cart_count",
                0
            ),
            "cart_total": cart_result.get(
                "total",
                0
            ),
            "cart_items": cart_result.get(
                "items",
                []
            )
        })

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

    @app.route("/payment/create-order", methods=["POST"])
    def create_payment_order(): 

        from services.tools import view_cart

        user_id = 1
        session["user_id"] = user_id

        cart_data = view_cart(user_id)

        if not cart_data.get("items"):
            return jsonify({
                "success": False,
                "message": "Your cart is empty."
            }), 400

        total = cart_data.get("total", 0)

        try:

            # Create a unique receipt
            receipt = (
                f"rp_{user_id}_{int(time.time())}"
            )

            razorpay_order = razorpay_client.order.create({
                "amount": int(total * 100),
                "currency": "INR",
                "receipt": receipt
            })

            # Store the Razorpay order ID on the server
            # so we don't blindly trust the ID sent by the browser.
            session["razorpay_order_id"] = (
                razorpay_order["id"]
            )

            session["razorpay_amount"] = int(total * 100)

            return jsonify({
                "success": True,
                "order_id": razorpay_order["id"],
                "amount": razorpay_order["amount"],
                "currency": razorpay_order["currency"],
                "key_id": os.getenv("RAZORPAY_KEY_ID")
            })

        except Exception as e:

            print(
                "Razorpay order creation error:",
                e
            )

            return jsonify({
                "success": False,
                "message": "Unable to create payment order."
            }), 500

    @app.route("/payment/verify", methods=["POST"])
    def verify_payment():   

        from services.tools import create_order

        user_id = 1
        session["user_id"] = user_id

        data = request.get_json(silent=True) or {}

        razorpay_payment_id = data.get(
            "razorpay_payment_id"
        )

        razorpay_order_id = data.get(
            "razorpay_order_id"
        )

        razorpay_signature = data.get(
            "razorpay_signature"
        )

        if not razorpay_payment_id:
            return jsonify({
                "success": False,
                "message": "Payment ID is missing."
            }), 400

        if not razorpay_order_id:
            return jsonify({
                "success": False,
                "message": "Razorpay order ID is missing."
            }), 400

        if not razorpay_signature:
            return jsonify({
                "success": False,
                "message": "Payment signature is missing."
            }), 400

        # Retrieve the order ID created by our server
        server_order_id = session.get(
            "razorpay_order_id"
        )

        if not server_order_id:

            return jsonify({
                "success": False,
                "message": "Payment session expired. Please try again."
            }), 400

        # Make sure the payment belongs to our order
        if razorpay_order_id != server_order_id:

            print(
                "Razorpay order ID mismatch:",
                razorpay_order_id,
                server_order_id
            )

            return jsonify({
                "success": False,
                "message": "Payment verification failed."
            }), 400

        try:

            # Verify Razorpay payment signature
            razorpay_client.utility.verify_payment_signature({
                "razorpay_order_id": server_order_id,
                "razorpay_payment_id": razorpay_payment_id,
                "razorpay_signature": razorpay_signature
            })

            print(
                "Razorpay payment signature verified."
            )

            # Only create the actual RevenuePilot order
            # AFTER successful payment verification.
            result = create_order(
                user_id,
                payment_id=razorpay_payment_id
            )

            if not result.get("success"):

                return jsonify({
                    "success": False,
                    "message": result.get(
                        "message",
                        "Payment verified but order creation failed."
                    )
                }), 500

            # Clear payment session data
            session.pop(
                "razorpay_order_id",
                None
            )

            session.pop(
                "razorpay_amount",
                None
            )

            return jsonify({
                "success": True,
                "message": "Payment successful!",
                "order_id": result["order_id"],
                "payment_id": razorpay_payment_id
            })

        except Exception as e:

            print(
                "Payment verification error:",
                e
            )

            return jsonify({
                "success": False,
                "message": (
                    "Payment verification failed. "
                    "The order was not placed."
                )
            }), 400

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